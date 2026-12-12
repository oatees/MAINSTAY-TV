# Companion Shorts Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Render three 1080x1920 caption-only companion shorts from the existing artist-spotlight scripts and research videos, honouring each script's editor notes.

**Architecture:** A single ffmpeg-driven tool parses the script files into timed caption cards, snaps card changes to beats detected from each source track, synthesises the noted SFX, mixes one audio track, then encodes one video chunk per caption (freezing frames where the notes require a hold), concatenates the video chunks and muxes the mixed audio. Captions are Pillow PNG overlays in the style of `tools/make_top3_vertical.py`. Tests use stdlib `unittest`; no new dependencies.

**Tech Stack:** Python 3.14, `imageio_ffmpeg` (ffmpeg binary), Pillow, numpy, `unittest`.

**Spec:** `docs/superpowers/specs/2026-12-12-companion-shorts-design.md`

## Global Constraints

- Output resolution: **1080x1920**, codecs **H.264 / AAC** (`libx264`, `aac`), `yuv420p`, 25 fps, `+faststart`.
- Output location: `Content-data/shorts/<slug>-9x16.mp4`; slugs `jollof`, `gimba`, `4sho`.
- Source start times: Jollof **18s**, GIMBA **14s**, 4Sho **8s**; footage runs continuously from there.
- Duration target per script: 45–60s; card timings come from the script's `[m:ss]` markers.
- Music: source track normalised to **-14 LUFS**, true peak **-2.5 dB**, fades at both ends.
- GIMBA: **no music from 0:32 to 0:38**; music resumes after.
- Beat snapping: nearest beat within **±0.15s**; ties prefer the earlier beat.
- Colours/fonts: `#0B1F3A`, `#2563EB`, white; Arial Black / Segoe UI from `C:\Windows\Fonts`.
- No spoken audio, no voice files, no TTS, no new dependencies, no publishing.
- Never move assets out of `Content-data/`. Cache goes in `.tools_cache/`.

## Review Focus

1. **Stage directions after a timecode** (`[0:00] (first frame: ...)`) must not become caption text — the caption is the next non-empty line. Test in Task 1 pins the first Jollof card to the exact "Four names..." line.
2. **The final "MainStay. New music, with context." line** must be one normal caption card that holds to the end, not duplicated or dropped. Task 1 asserts it is the last card; Task 5 asserts the last chunk duration covers it.
3. **GIMBA's silent window** must be exactly 0:32–0:38 with music resuming. Task 3 measures the mixed audio in that window and just outside it.
4. **Beat snapping with ties or sparse beats** must not reorder or collapse cards. Task 2 pins tie/precedence and max-shift behaviour.
5. **SFX cue placement and mix headroom** — a cue must land at its named caption time and the mix must not clip. Task 3 checks cue offsets and true peak.

---

### Task 1: Script caption parser

**Files:**
- Create: `tools/make_companion_shorts.py` (only `Caption` dataclass and `parse_captions` here)
- Test: `tests/test_companion_shorts.py`

**Interfaces:**
- Consumes: a `Path` to one of the three files in `scripts/`.
- Produces: `Caption(start: float, text: str)` and `parse_captions(path: Path) -> list[Caption]`, ordered by start time. Later tasks use these exact names.

- [ ] **Step 1: Write the failing tests**

Also define the shared test helpers used by later tasks in this file: `probe_duration(Path) -> float`, `probe_mean_volume(Path, start=0.0, end=None) -> float`, `probe_video_size(Path) -> tuple[int, int]`, `probe_peak_time(Path, window) -> float | None`, `make_click_track(tmp_path, interval, count) -> Path`, `make_silence(tmp_path, seconds) -> Path`, and fixtures `source_video` and `mixed_audio` (short ffmpeg-generated clips). All use `imageio_ffmpeg` only.

```python
from pathlib import Path
from tools.make_companion_shorts import parse_captions

ROOT = Path(__file__).resolve().parent.parent

def test_first_card_uses_line_after_stage_direction():
    cards = parse_captions(ROOT / "scripts/jollof_short.md")
    assert cards[0].start == 0.0
    assert cards[0].text == (
        "Four names. One table. And a plate of jollof that's about to travel "
        "further than the budget."
    )

def test_editor_notes_and_headings_are_excluded():
    cards = parse_captions(ROOT / "scripts/gimba_short.md")
    assert all("proof:" not in c.text.lower() for c in cards)
    assert all("word count" not in c.text.lower() for c in cards)
    assert all(not c.text.startswith("#") for c in cards)

def test_final_line_is_a_caption_card():
    for name in ("jollof_short.md", "gimba_short.md", "4sho_short.md"):
        cards = parse_captions(ROOT / "scripts" / name)
        assert cards[-1].text == "MainStay. New music, with context."
        assert cards[-1].start > 40.0

def test_named_cards_exist_at_expected_times():
    gimba = {c.start: c.text for c in parse_captions(ROOT / "scripts/gimba_short.md")}
    assert "Two hundred and sixty-four views" in gimba[32.0]
    four = {c.start: c.text for c in parse_captions(ROOT / "scripts/4sho_short.md")}
    assert "algorithm's asleep" in four[34.0]
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m unittest tests.test_companion_shorts -v`
Expected: FAIL with import error for `parse_captions`.

- [ ] **Step 3: Implement `parse_captions`**

In `tools/make_companion_shorts.py`: match `^\[(\d+):(\d{2})\]`, convert to seconds, ignore any trailing parenthetical on the marker line, take the next non-empty line as `text`; stop at the second `---` delimiter (start of editor notes). Add `Caption` as a `dataclass(frozen=True)`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m unittest tests.test_companion_shorts -v`
Expected: PASS (4 tests).

- [ ] **Step 5: Commit**

```bash
git add tools/make_companion_shorts.py tests/test_companion_shorts.py
git commit -m "feat: parse artist-spotlight scripts into timed captions"
```

---

### Task 2: Beat detection and caption snapping

**Files:**
- Modify: `tools/make_companion_shorts.py`
- Modify: `tests/test_companion_shorts.py`

**Interfaces:**
- Consumes: a source video `Path` or a WAV `Path`; `list[Caption]` from Task 1.
- Produces: `detect_beats(audio: Path) -> list[float]` and `snap_captions(captions: list[Caption], beats: list[float], max_shift: float = 0.15) -> list[Caption]`, same `Caption` type.

- [ ] **Step 1: Write the failing tests**

```python
from tools.make_companion_shorts import detect_beats, snap_captions, Caption

def test_detects_regular_click_track(tmp_path):
    # ffmpeg-generated 0.5s click track; helper in the test file
    wav = make_click_track(tmp_path, interval=0.5, count=8)
    beats = detect_beats(wav)
    assert len(beats) >= 6
    for expected, actual in zip([i * 0.5 for i in range(6)], beats[:6]):
        assert abs(actual - expected) < 0.08

def test_silence_has_no_beats(tmp_path):
    wav = make_silence(tmp_path, seconds=2)
    assert detect_beats(wav) == []

def test_snap_prefers_nearer_beat_and_earlier_on_tie():
    cards = [Caption(0.12, "a"), Caption(0.88, "b")]
    snapped = snap_captions(cards, [0.0, 0.5, 1.0], max_shift=0.15)
    assert [c.start for c in snapped] == [0.0, 1.0]

def test_snap_leaves_cards_beyond_max_shift_untouched():
    cards = [Caption(3.0, "a")]
    assert snap_captions(cards, [0.0, 0.5], 0.15)[0].start == 3.0
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m unittest tests.test_companion_shorts -v`
Expected: FAIL with import error for `detect_beats`.

- [ ] **Step 3: Implement beat detection and snapping**

`detect_beats`: call ffmpeg to decode mono 22050 Hz `s16le` PCM, build an RMS envelope in numpy with a 10ms hop, find local maxima at least 1.3x the local mean and at least 0.25s apart, return times in seconds. `snap_captions`: for each card choose the nearest beat; on equal distance choose the earlier; only apply when the distance is `<= max_shift`; never change order.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m unittest tests.test_companion_shorts -v`
Expected: PASS (8 tests).

- [ ] **Step 5: Commit**

```bash
git add tools/make_companion_shorts.py tests/test_companion_shorts.py
git commit -m "feat: detect beats and snap caption changes to them"
```

---

### Task 3: SFX synthesis and mixed audio track

**Files:**
- Modify: `tools/make_companion_shorts.py`
- Modify: `tests/test_companion_shorts.py`

**Interfaces:**
- Consumes: source video `Path`, `start` seconds, duration, snapped `list[Caption]`, cue names from the design (`clink`, `taxi`, `scratch`, `drop`).
- Produces: `make_sfx(name: str, out: Path) -> Path` and `build_audio(source: Path, start: float, duration: float, cues: list[tuple[float, str]], gimba_dropout: bool, out: Path) -> Path`. `out` is the final mixed WAV.

- [ ] **Step 1: Write the failing tests**

```python
from tools.make_companion_shorts import make_sfx, build_audio

def test_each_sfx_is_non_silent_and_short(tmp_path):
    for name in ("clink", "taxi", "scratch", "drop"):
        p = make_sfx(name, tmp_path / f"{name}.wav")
        assert p.exists()
        assert 0.05 <= probe_duration(p) <= 1.5
        assert probe_mean_volume(p) > -60  # dB, not silence

def test_gimba_dropout_is_silent_only_between_32_and_38(tmp_path, source_video):
    out = build_audio(source_video, 14.0, 55.0, [], True, tmp_path / "mix.wav")
    assert -70 < probe_mean_volume(out, start=30.0, end=31.5) < 0
    assert probe_mean_volume(out, start=33.0, end=37.0) < -60
    assert -70 < probe_mean_volume(out, start=39.0, end=40.5) < 0

def test_sfx_cues_are_placed_at_their_caption_times(tmp_path, source_video):
    out = build_audio(source_video, 18.0, 20.0, [(5.0, "scratch")], False,
                      tmp_path / "cue.wav")
    assert probe_peak_time(out, window=(4.8, 5.5)) is not None
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m unittest tests.test_companion_shorts -v`
Expected: FAIL with import error for `make_sfx`.

- [ ] **Step 3: Implement SFX and audio mixing**

`make_sfx` uses ffmpeg `anoisesrc`/`sine` plus `afade` and filters to produce a distinct short cue per name. `build_audio` trims the source audio from `start` for `duration`, applies `loudnorm=I=-14:TP=-2.5:LRA=11`, applies `volume='if(between(t,32,38),0,1)':eval=frame` when `gimba_dropout` is true, delays each SFX by its cue time and mixes with `amix`, then applies `afade=t=in:st=0:d=0.4` and `afade=t=out:st=duration-0.5:d=0.5`. All ffmpeg calls go through the existing `run()` helper pattern from `tools/make_top3_vertical.py`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m unittest tests.test_companion_shorts -v`
Expected: PASS (11 tests).

- [ ] **Step 5: Commit**

```bash
git add tools/make_companion_shorts.py tests/test_companion_shorts.py
git commit -m "feat: synthesise SFX cues and build the music mix"
```

---

### Task 4: Caption overlay rendering

**Files:**
- Modify: `tools/make_companion_shorts.py`
- Modify: `tests/test_companion_shorts.py`

**Interfaces:**
- Consumes: `Caption.text`, card index and the 1080x1920 canvas size.
- Produces: `render_overlay(caption: Caption, index: int, out: Path) -> Path`, a transparent 1080x1920 PNG.

- [ ] **Step 1: Write the failing tests**

```python
from PIL import Image
from tools.make_companion_shorts import render_overlay, Caption

def test_overlay_is_canvas_sized_and_has_panel(tmp_path):
    p = render_overlay(Caption(0.0, "Four names. One table."), 0, tmp_path / "0.png")
    img = Image.open(p)
    assert img.size == (1080, 1920)
    assert img.mode == "RGBA"
    assert img.getpixel((80, 700))[3] > 0  # panel present in the safe area

def test_long_caption_wraps_within_canvas(tmp_path):
    p = render_overlay(Caption(0.0, "A very long caption " * 12), 1, tmp_path / "1.png")
    img = Image.open(p)
    assert img.getbbox() is not None
    assert img.getbbox()[3] <= 1920
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m unittest tests.test_companion_shorts -v`
Expected: FAIL with import error for `render_overlay`.

- [ ] **Step 3: Implement `render_overlay`**

Use Pillow: transparent RGBA canvas; small "MAINSTAY · @MAINSTAY" slug at the top; translucent navy panel in the upper-middle safe area; white Arial Black text, wrapped and auto-shrunk to fit 920px width; tiny blue accent bar. Reuse `font`/`tracked`/`wrap`/`fit` helpers from `tools/make_top3_vertical.py` (copy them into the tool; do not import that script).

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m unittest tests.test_companion_shorts -v`
Expected: PASS (13 tests).

- [ ] **Step 5: Commit**

```bash
git add tools/make_companion_shorts.py tests/test_companion_shorts.py
git commit -m "feat: render caption overlays for vertical shorts"
```

---

### Task 5: Video chunk build, concat, mux and CLI

**Files:**
- Modify: `tools/make_companion_shorts.py`
- Modify: `tests/test_companion_shorts.py`

**Interfaces:**
- Consumes: `Short` config (slug, script path, source path, start, cues, holds), `list[Caption]`, mixed audio `Path`.
- Produces: `build_short(short: Short, captions: list[Caption], audio: Path, out_dir: Path | None = None) -> Path` returning the final MP4 (`out_dir` defaults to `Content-data/shorts/`), and `main()` building all three shorts. `Short` is a `dataclass` with fields `slug: str`, `script: Path`, `source: Path`, `start: float`, `cues: list[tuple[float, str]]`, `holds: dict[float, str]` (card start → hold kind).

- [ ] **Step 1: Write the failing tests**

```python
from tools.make_companion_shorts import build_short, SHORTS, Short

def test_short_config_matches_spec():
    assert [s.slug for s in SHORTS] == ["jollof", "gimba", "4sho"]
    assert [s.start for s in SHORTS] == [18.0, 14.0, 8.0]

def test_build_short_produces_vertical_mp4(tmp_path, source_video, mixed_audio):
    short = Short("test", ROOT / "scripts/jollof_short.md", source_video, 18.0, [], {})
    cards = [Caption(0.0, "Four names. One table."), Caption(5.0, "MainStay. New music, with context.")]
    out = build_short(short, cards, mixed_audio, out_dir=tmp_path)
    assert out.exists()
    assert probe_duration(out) > 5.0
    assert probe_video_size(out) == (1080, 1920)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m unittest tests.test_companion_shorts -v`
Expected: FAIL with import error for `build_short`.

- [ ] **Step 3: Implement `build_short` and `main`**

For each caption card: duration = next card start minus this start (last card holds to the end of the mixed audio). Encode a video-only chunk from `source` at `short.start + card.start`, using the same blurred-background/centred-foreground filter graph as `tools/make_top3_vertical.py` and overlaying the PNG from Task 4; when `card.start` appears in `short.holds`, use a looped still frame from the contact-sheet frame for that card instead of moving footage, with a 0.3s fade in/out. Concatenate chunks with `-f concat -c copy`, then mux the single mixed audio track with `-c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart` into `out_dir` (default `Content-data/shorts/`) as `<slug>-9x16.mp4`. `main()` builds all three in order, printing each output path. Cue times as `(seconds, name)`: Jollof `[(0.0, "clink"), (25.0, "drop")]`, GIMBA `[(23.0, "taxi")]`, 4Sho `[(0.0, "scratch")]`; holds: Jollof `{42.0: "wide"}`, GIMBA `{8.0: "drone"}`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m unittest tests.test_companion_shorts -v`
Expected: PASS (15 tests).

- [ ] **Step 5: Commit**

```bash
git add tools/make_companion_shorts.py tests/test_companion_shorts.py
git commit -m "feat: build and mux vertical companion shorts"
```

---

### Task 6: Full render and verification

**Files:**
- Modify: `tools/make_companion_shorts.py` (only if verification uncovers a defect)
- Create: `Content-data/shorts/` outputs (generated, committed only if the repo tracks generated media)

**Interfaces:**
- Consumes: all functions above.
- Produces: three MP4s and a QA report in the final message.

- [ ] **Step 1: Run the full build**

Run: `python tools/make_companion_shorts.py`
Expected: three paths printed under `Content-data/shorts/`.

- [ ] **Step 2: Verify each output with ffmpeg**

Run for each slug:
`python -c "import subprocess, imageio_ffmpeg; f=imageio_ffmpeg.get_ffmpeg_exe(); print(subprocess.run([f,'-hide_banner','-i','Content-data/shorts/<slug>-9x16.mp4'],capture_output=True,text=True).stderr)"`
Expected: `1080x1920`, duration between 45 and 60s, one H.264 video stream and one AAC audio stream. Also confirm GIMBA silence at 0:32–0:38 with the helper from Task 3.

- [ ] **Step 3: Generate a visual QA contact sheet**

Run: a short python snippet using ffmpeg `-vf fps=1/10,scale=270:480,tile=3x2` on each output, writing PNGs to `.tools_cache/shorts_qa/`.
Expected: six frames per short, viewable, captions inside the safe area.

- [ ] **Step 4: Read the outputs top to bottom**

Check that each hook question is answered by the last caption, the SFX land on their named lines, and no caption is clipped or duplicated.

- [ ] **Step 5: Commit**

```bash
git add tools/make_companion_shorts.py tests/test_companion_shorts.py
git commit -m "feat: render three companion shorts and verify outputs"
```
