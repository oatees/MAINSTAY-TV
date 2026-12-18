"""Build the MainStay TV companion shorts from the artist-spotlight scripts.

Renders vertical 1080x1920 caption-only shorts from the scripts in `scripts/`
over each source video's own audio. Visuals follow DESIGN.md "Blue on Ink":
ink #0B1220, accent blue #3B8CFF, soft blue #9CC4FF, Archivo type, square
corners, edge bar, sticker tag and a tracked lockup.

Run:
    python tools/make_companion_shorts.py

Output: Content-data/shorts/<slug>-9x16.mp4
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "design" / "spotlights" / "ara-africa" / "assets" / "fonts"

# Blue on Ink palette (DESIGN.md).
INK = (11, 18, 32)
BLUE = (59, 140, 255)
BLUE_SOFT = (156, 196, 255)
PAPER = (246, 248, 252)
BODY = (199, 211, 230)
MUTED = (131, 149, 176)
RULE = (34, 49, 74)

CANVAS_W, CANVAS_H = 1080, 1920

BUILD = ROOT / ".tools_cache" / "companion_shorts"
DEFAULT_OUT_DIR = ROOT / "Content-data" / "shorts"

_FPS = 25
_FRAME_W, _FRAME_H = 1080, 608       # 16:9 excerpt at full width
_FRAME_Y = 410                       # top of the excerpt
_FOOTER_TAIL = 5.0                   # seconds the final caption holds for
_HOLD_FADE = 0.3
_HOLD_TOLERANCE = 0.25               # beat snapping can nudge a card start
_FRAME_INTERVAL = 2.0                # contact-sheet frame sampling interval
_WEEK_TAG = "WEEK 51"
_HANDLE = "@mainstaytv · @mainstaytv267"

_MARKER = re.compile(r"^\[(\d+):(\d{2})\]")

_SAMPLE_RATE = 22050
_HOP_SECONDS = 0.01
_PEAK_RATIO = 1.3
_MIN_BEAT_GAP = 0.25
_SILENCE_FLOOR = 0.01  # ~ -40 dBFS; digital silence must never yield a beat

# Source expression and finishing filters for each named sound effect.  Each
# cue is short, mono and synthesised from a single lavfi source so `make_sfx`
# needs no external audio assets.
_SFX_SPECS = {
    "clink": (
        "sine=frequency=1760:sample_rate=22050:duration=0.30",
        "afade=t=in:st=0:d=0.005,afade=t=out:st=0.02:d=0.28,volume=0.7",
    ),
    "taxi": (
        "anoisesrc=color=brown:sample_rate=22050:duration=0.55",
        "bandpass=f=420:width_type=o:w=1.6,afade=t=in:st=0:d=0.02,"
        "afade=t=out:st=0.15:d=0.40,volume=2.0",
    ),
    "scratch": (
        "anoisesrc=color=white:sample_rate=22050:duration=0.35",
        "highpass=f=900,afade=t=in:st=0:d=0.01,"
        "afade=t=out:st=0.08:d=0.27,volume=0.5",
    ),
    "drop": (
        "sine=frequency=110:sample_rate=22050:duration=0.65",
        "lowpass=f=400,afade=t=in:st=0:d=0.01,"
        "afade=t=out:st=0.05:d=0.60,volume=0.8",
    ),
}


def run(args: list[str]) -> None:
    """Run ffmpeg (or any command), raising with its tail on failure."""
    result = subprocess.run(args, capture_output=True, text=True, errors="ignore")
    if result.returncode != 0:
        tail = "\n".join(result.stderr.splitlines()[-25:])
        raise RuntimeError(f"ffmpeg failed:\n{tail}")


@dataclass(frozen=True)
class Caption:
    """One spoken caption card, keyed by its start time in seconds."""

    start: float
    text: str


@dataclass(frozen=True)
class Short:
    """One companion short's fixed build configuration."""

    slug: str
    script: Path
    source: Path
    start: float
    cues: list[tuple[float, str]]      # (seconds, name), relative to the clip
    holds: dict[float, str]            # card start (seconds) -> hold kind


SHORTS = [
    Short("crash-out-like-ye", ROOT / "scripts/crash_out_like_ye_short.md",
          ROOT / "research/bSFHXYu2Rnk/video.mp4", 0.0,
          [], {36.0: "hallway"}),
    Short("time-oclock", ROOT / "scripts/time_oclock_short.md",
          ROOT / "research/31NhhaS12DU/video.mp4", 0.0,
          [], {}),
    Short("deep-in-my-heart", ROOT / "scripts/deep_in_my_heart_short.md",
          ROOT / "research/cxVWKLM7QjA/video.mp4", 0.0,
          [], {}),
]


def parse_captions(path: Path) -> list[Caption]:
    """Read a script and return its spoken lines as timed caption cards.

    A ``[m:ss]`` marker starts a card; any stage direction in parentheses on
    that same line is ignored and the next non-empty line is the card text.
    The script's second ``---`` delimiter opens the editor notes, so parsing
    stops there.
    """
    captions: list[Caption] = []
    pending: float | None = None
    delimiters = 0

    for raw_line in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()

        if line == "---":
            delimiters += 1
            if delimiters == 2:
                break
            pending = None
            continue

        marker = _MARKER.match(line)
        if marker:
            minutes, seconds = (int(part) for part in marker.groups())
            pending = float(minutes * 60 + seconds)
            continue

        if not line or pending is None:
            continue

        captions.append(Caption(pending, line))
        pending = None

    return sorted(captions, key=lambda caption: caption.start)


def _decode_mono_pcm(audio: Path) -> np.ndarray:
    """Decode ``audio``'s first audio stream to mono 22050 Hz s16le PCM."""
    result = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error",
         "-nostdin", "-i", str(audio), "-vn", "-map", "0:a:0",
         "-ac", "1", "-ar", str(_SAMPLE_RATE), "-c:a", "pcm_s16le",
         "-f", "s16le", "pipe:1"],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", "replace"))
    return np.frombuffer(result.stdout, dtype="<i2")


def detect_beats(audio: Path) -> list[float]:
    """Return transient times (seconds) found in ``audio``'s first audio stream.

    A 10 ms RMS envelope is compared against its local mean; a frame qualifies
    as a beat when it is at least 1.3x that mean, sits above the silence floor
    and is the end of a local plateau.  Kept beats are at least 0.25 s apart.
    """
    pcm = _decode_mono_pcm(audio)
    hop = max(1, int(round(_HOP_SECONDS * _SAMPLE_RATE)))
    frame_count = pcm.size // hop
    if frame_count == 0:
        return []

    frames = pcm[: frame_count * hop].reshape(frame_count, hop)
    envelope = np.sqrt(np.mean((frames.astype(np.float64) / 32768.0) ** 2, axis=1))

    half = max(1, int(round(_MIN_BEAT_GAP / 2 / _HOP_SECONDS)))
    kernel = np.full(2 * half + 1, 1.0 / (2 * half + 1))
    local_mean = np.convolve(envelope, kernel, mode="same")

    # Edge-padding lets a peak at the very first frame (e.g. a click at t=0)
    # be detected just like any interior peak.
    neighbours = np.pad(envelope, (1, 1), mode="edge")
    gap_frames = max(1, int(round(_MIN_BEAT_GAP / _HOP_SECONDS)))
    beats: list[float] = []
    last_frame = -gap_frames
    for frame in range(len(envelope)):
        value = float(envelope[frame])
        if value <= _SILENCE_FLOOR:
            continue
        if value < _PEAK_RATIO * local_mean[frame]:
            continue
        if value < neighbours[frame] or value <= neighbours[frame + 2]:
            continue
        if frame - last_frame < gap_frames:
            continue
        beats.append(frame * _HOP_SECONDS)
        last_frame = frame

    return beats


def snap_captions(
    captions: list[Caption], beats: list[float], max_shift: float = 0.15
) -> list[Caption]:
    """Move each card to its nearest beat within ``max_shift`` seconds.

    Ties go to the earlier beat and the input order is preserved.  Cards with
    no beat close enough are returned unchanged.
    """
    snapped: list[Caption] = []
    for caption in captions:
        if not beats:
            snapped.append(caption)
            continue
        # The (distance, beat) key makes equal distances resolve to the earlier beat.
        nearest = min(beats, key=lambda beat: (abs(caption.start - beat), beat))
        if abs(caption.start - nearest) <= max_shift:
            snapped.append(Caption(nearest, caption.text))
        else:
            snapped.append(caption)
    return snapped


def make_sfx(name: str, out: Path) -> Path:
    """Synthesise one named cue as a short mono WAV and return its path."""
    if name not in _SFX_SPECS:
        raise ValueError(f"unknown SFX cue: {name!r}")
    source, filters = _SFX_SPECS[name]
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    run([
        FFMPEG, "-y", "-f", "lavfi", "-i", source,
        "-af", filters, "-ac", "1", "-ar", str(_SAMPLE_RATE),
        "-c:a", "pcm_s16le", str(out),
    ])
    return out


def build_audio(
    source: Path,
    start: float,
    duration: float,
    cues: list[tuple[float, str]],
    gimba_dropout: bool,
    out: Path,
) -> Path:
    """Trim, normalise and mix the source music with delayed SFX cues.

    ``cues`` holds ``(seconds, name)`` pairs measured from the start of the
    trimmed clip.  When ``gimba_dropout`` is set, the music is muted throughout
    the 32-38 second window (the on-screen view-count reveal).
    """
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="companion_sfx_") as tmp:
        args = [
            FFMPEG, "-y", "-ss", str(start), "-t", str(duration), "-i", str(source)
        ]
        graph = []

        music = "loudnorm=I=-14:TP=-2.5:LRA=11"
        graph.append(f"[0:a]{music}[music]")
        labels = ["[music]"]

        for index, (seconds, name) in enumerate(cues, start=1):
            cue_path = make_sfx(name, Path(tmp) / f"cue-{index}-{name}.wav")
            args += ["-i", str(cue_path)]
            delay_ms = int(round(max(0.0, seconds) * 1000))
            graph.append(f"[{index}:a]adelay={delay_ms}[c{index}]")
            labels.append(f"[c{index}]")

        fade_out_st = max(0.0, duration - 0.5)
        graph.append(
            "".join(labels) + f"amix=inputs={len(labels)}:normalize=0[body];"
            f"[body]afade=t=in:st=0:d=0.4,"
            f"afade=t=out:st={fade_out_st}:d=0.5[aout]"
        )
        args += [
            "-filter_complex", ";".join(graph),
            "-map", "[aout]", "-t", str(duration),
            "-ac", "1", "-ar", str(_SAMPLE_RATE),
            "-c:a", "pcm_s16le", str(out),
        ]
        run(args)

    if gimba_dropout:
        pcm = _decode_mono_pcm(out).copy()
        s0 = max(0, int(round(32.0 * _SAMPLE_RATE)))
        s1 = min(pcm.size, int(round(38.0 * _SAMPLE_RATE)))
        pcm[s0:s1] = 0
        import wave
        with wave.open(str(out), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(_SAMPLE_RATE)
            wf.writeframes(pcm.tobytes())

    return out


def archivo(weight: int, size: int) -> ImageFont.FreeTypeFont:
    """Load the bundled Archivo static weight (400 / 700 / 900)."""
    static = "Archivo-900.ttf" if weight >= 800 else "Archivo-700.ttf" if weight >= 600 else "Archivo-400.ttf"
    return ImageFont.truetype(str(FONT_DIR / static), size)


def tracked(draw, xy, text, fnt, fill, tracking=3.0):
    """Draw letter-spaced text; mirrors the Top-3 vertical overlay helper."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


def tracked_width(text, fnt, tracking):
    return sum(fnt.getlength(ch) for ch in text) + tracking * max(len(text) - 1, 0)


def wrap(draw, text, fnt, max_width):
    """Break ``text`` into lines no wider than ``max_width``."""
    words, lines, line = text.split(), [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if draw.textlength(candidate, font=fnt) <= max_width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def _sticker(text: str) -> Image.Image:
    """Blue square-cornered sticker tag, rotated -4 degrees, ink heavy caps."""
    f = archivo(900, 30)
    tracking = 2.6
    tw = tracked_width(text, f, tracking)
    pad_x, pad_y = 22, 15
    w, h = int(tw + pad_x * 2), int(30 + pad_y * 2)
    tag = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tag)
    td.rectangle([0, 0, w - 1, h - 1], fill=BLUE + (255,))
    tracked(td, (pad_x, pad_y - 3), text, f, INK + (255,), tracking)
    return tag.rotate(-4, expand=True, resample=Image.BICUBIC)


def render_overlay(caption: Caption, index: int, out: Path) -> Path:
    """Render one caption card as a transparent 1080x1920 RGBA PNG.

    Blue on Ink: blue-square + tracked soft-blue lockup, blue rule, rotated
    week sticker tag, square-cornered ink caption panel with an accent-blue
    edge bar and paper Archivo 900 copy, and a blue-square handle footer.
    ``index`` is kept for call compatibility.
    """
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Lockup: blue square + MAINSTAY TV in tracked soft blue, top-left.
    sq = 26
    d.rectangle([72, 92, 72 + sq, 92 + sq], fill=BLUE + (255,))
    tracked(d, (72 + sq + 16, 86), "MAINSTAY TV", archivo(700, 28),
            BLUE_SOFT + (255,), 4.4)

    # Blue rule under the lockup.
    d.rectangle([72, 154, 272, 162], fill=BLUE + (255,))

    # Rotated week sticker tag, top-right.
    sticker = _sticker(_WEEK_TAG)
    img.alpha_composite(sticker, (CANVAS_W - 64 - sticker.width, 80))

    # Caption panel in the upper-middle safe area, square corners, no shadow.
    panel_top = 1052
    panel_left, panel_right = 48, 1032
    text_x, text_w = panel_left + 42, 890
    size = 72
    while size > 40:
        text_font = archivo(900, size)
        lines = wrap(d, caption.text, text_font, text_w)
        line_h = size + 10
        if len(lines) * line_h + 88 <= 390:
            break
        size -= 2
    panel_bottom = panel_top + 44 + len(lines) * line_h + 40
    d.rectangle([panel_left, panel_top, panel_right, panel_bottom],
                fill=INK + (232,))
    d.rectangle([panel_left, panel_top, panel_left + 12, panel_bottom],
                fill=BLUE + (255,))

    text_y = panel_top + 40
    for line in lines:
        d.text((text_x, text_y), line, font=text_font, fill=PAPER + (255,))
        text_y += line_h

    # Footer: blue square + handle, clear of the bottom UI zone.
    foot_y = 1490
    d.rectangle([72, foot_y + 6, 90, foot_y + 24], fill=BLUE + (255,))
    tracked(d, (106, foot_y), _HANDLE, archivo(700, 24),
            MUTED + (255,), 2.2)

    img.save(out)
    return out


def _audio_duration(audio: Path) -> float:
    """Return the duration in seconds of ``audio``'s first audio stream."""
    return _decode_mono_pcm(audio).size / _SAMPLE_RATE


def _held_kind(short: Short, card_start: float) -> str | None:
    """Find the hold kind for a card, allowing beat-snapping's small nudge."""
    for start, kind in short.holds.items():
        if abs(start - card_start) <= _HOLD_TOLERANCE:
            return kind
    return None


def _hold_frame(short: Short, source_time: float, cache: Path) -> Path:
    """Return the contact-sheet still representing ``source_time``.

    Sampled frames live beside the source in ``frames/`` and are numbered from
    1 at 0 s, one every two seconds.  Sources without those samples (e.g. a
    generated test clip) fall back to extracting the same frame from source.
    """
    index = int(round(source_time / _FRAME_INTERVAL)) + 1
    sample = Path(short.source).parent / "frames" / f"frame_{index:04d}.jpg"
    if sample.exists():
        return sample

    still = cache / f"hold-{source_time:.3f}.jpg"
    run([FFMPEG, "-y", "-ss", str(source_time), "-i", str(short.source),
         "-frames:v", "1", "-q:v", "2", str(still)])
    return still


def _encode_chunk(
    source: Path, start: float, duration: float, overlay: Path,
    still: Path | None, out: Path,
) -> Path:
    """Encode one video-only 1080x1920 chunk with the caption overlay burnt in."""
    if still is not None:
        video_input = ["-loop", "1", "-framerate", str(_FPS),
                       "-t", str(duration), "-i", str(still)]
        fade_out = _HOLD_FADE
    else:
        video_input = ["-ss", str(start), "-t", str(duration), "-i", str(source)]
        fade_out = 0.4

    # Blurred full-frame background, 16:9 excerpt centred, caption layer on top.
    vf = (
        "[0:v]split=2[a][b];"
        f"[b]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,"
        f"gblur=sigma=14,scale={CANVAS_W}:{CANVAS_H}:flags=bicubic,"
        "eq=brightness=-0.12:saturation=0.85[bg];"
        f"[a]scale={_FRAME_W}:{_FRAME_H}:flags=lanczos,setsar=1[fg];"
        f"[bg][fg]overlay=0:{_FRAME_Y}[base];"
        f"[base][1:v]overlay=0:0,"
        f"fade=t=in:st=0:d=0.3,fade=t=out:st={max(0.0, duration - fade_out):.3f}:d={fade_out},"
        "format=yuv420p,setsar=1[v]"
    )
    run([
        FFMPEG, "-y", *video_input,
        "-loop", "1", "-framerate", str(_FPS), "-t", str(duration), "-i", str(overlay),
        "-filter_complex", vf,
        "-map", "[v]", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(_FPS), str(out),
    ])
    return out


def build_short(
    short: Short, captions: list[Caption], audio: Path, out_dir: Path | None = None,
) -> Path:
    """Build one vertical short from caption cards and a ready mixed audio WAV.

    Each card becomes a video-only chunk lasting until the next card (the last
    one lasts to the end of ``audio``).  Chunks are concatenated without
    re-encoding, then the mixed audio is muxed into the final MP4.
    """
    if not captions:
        raise ValueError(f"{short.slug}: no caption cards to build")

    audio = Path(audio)
    out_dir = Path(out_dir) if out_dir is not None else DEFAULT_OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    cache = BUILD / short.slug
    cache.mkdir(parents=True, exist_ok=True)
    total = _audio_duration(audio)

    with tempfile.TemporaryDirectory(prefix=f"companion_{short.slug}_") as tmp:
        tmp = Path(tmp)
        parts: list[Path] = []

        for index, caption in enumerate(captions):
            next_start = captions[index + 1].start if index + 1 < len(captions) else total
            duration = max(0.0, next_start - caption.start)
            if duration <= 0:
                continue

            overlay = render_overlay(caption, len(parts), cache / f"card-{index:02d}.png")
            still = None
            if _held_kind(short, caption.start) is not None:
                still = _hold_frame(short, short.start + caption.start, cache)

            part = cache / f"chunk-{index:02d}.mp4"
            _encode_chunk(short.source, short.start + caption.start, duration,
                          overlay, still, part)
            parts.append(part)

        if not parts:
            raise ValueError(f"{short.slug}: no chunks with positive duration")

        listing = tmp / "concat.txt"
        listing.write_text(
            "".join(f"file '{part.as_posix()}'\n" for part in parts), encoding="utf-8"
        )
        silent = tmp / "video.mp4"
        run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
             "-c", "copy", str(silent)])

        final = out_dir / f"{short.slug}-9x16.mp4"
        run([
            FFMPEG, "-y", "-i", str(silent), "-i", str(audio),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
            "-shortest", "-movflags", "+faststart", str(final),
        ])

    return final


def main() -> list[Path]:
    """Parse, snap, mix and build all three companion shorts in order."""
    BUILD.mkdir(parents=True, exist_ok=True)
    outputs: list[Path] = []
    for short in SHORTS:
        # detect_beats returns source-absolute timestamps; captions are clip-relative.
        beats = [b - short.start for b in detect_beats(short.source)]
        cards = snap_captions(parse_captions(short.script), beats)
        duration = cards[-1].start + _FOOTER_TAIL
        audio = build_audio(short.source, short.start, duration, short.cues,
                            short.slug == "gimba", BUILD / short.slug / "mix.wav")
        final = build_short(short, cards, audio)
        print(final)
        outputs.append(final)
    return outputs


if __name__ == "__main__":
    main()
