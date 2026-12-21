"""Tests and shared media helpers for the companion-shorts toolchain.

The media helpers are deliberately plain (lru-cached) callables so they work
under stdlib ``unittest``, which is the runner used here.  All ffmpeg access
goes through ``imageio_ffmpeg``; no ffprobe binary or extra dependency is used.
"""

from __future__ import annotations

import functools
import math
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image

from tools.make_companion_shorts import (
    SHORTS,
    Caption,
    Short,
    build_audio,
    build_short,
    detect_beats,
    make_sfx,
    parse_captions,
    render_overlay,
    snap_captions,
)

ROOT = Path(__file__).resolve().parent.parent
SAMPLE_RATE = 22050
_FIXTURES = Path(tempfile.gettempdir()) / "companion_shorts_fixtures"


def _ffmpeg(*args: str, capture: bool = False) -> subprocess.CompletedProcess:
    """Run the bundled ffmpeg binary with quiet, non-interactive defaults."""
    return subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error",
         "-nostdin", "-y", *map(str, args)],
        capture_output=capture,
        text=capture,
        check=False,
    )


def _probe_text(path: Path) -> str:
    result = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-i", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stderr


def _decode_pcm(path: Path) -> np.ndarray:
    """Decode a file's first audio stream to mono 22050 Hz signed 16-bit PCM."""
    result = subprocess.run(
        [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error",
         "-nostdin", "-i", str(path), "-vn", "-map", "0:a:0",
         "-ac", "1", "-ar", str(SAMPLE_RATE), "-c:a", "pcm_s16le",
         "-f", "s16le", "pipe:1"],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode("utf-8", "replace"))
    return np.frombuffer(result.stdout, dtype="<i2")


def probe_duration(path: Path) -> float:
    """Return the container duration in seconds, as reported by ffmpeg."""
    match = re.search(r"Duration:\s*(\d+):(\d{2}):(\d+(?:\.\d+)?)", _probe_text(path))
    if not match:
        raise AssertionError(f"No duration found for {path}")
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def probe_mean_volume(path: Path, start: float = 0.0, end: float | None = None) -> float:
    """Return mean RMS level in dBFS over ``[start, end)`` of ``path``."""
    pcm = _decode_pcm(path)
    first = int(max(0.0, start) * SAMPLE_RATE)
    last = len(pcm) if end is None else min(len(pcm), int(max(0.0, end) * SAMPLE_RATE))
    window = pcm[first:last]
    if window.size == 0:
        return -120.0
    rms = math.sqrt(float(np.mean((window.astype(np.float64) / 32768.0) ** 2)))
    return 20.0 * math.log10(max(rms, 1e-9))


def probe_video_size(path: Path) -> tuple[int, int]:
    """Return ``(width, height)`` of the first video stream in ``path``."""
    match = re.search(r"Video:.*?\b(\d{2,5})x(\d{2,5})\b", _probe_text(path))
    if not match:
        raise AssertionError(f"No video size found for {path}")
    return int(match.group(1)), int(match.group(2))


def probe_peak_time(path: Path, window: tuple[float, float]) -> float | None:
    """Return the time of the loudest sample inside ``window``, or ``None``.

    ``None`` means the window is effectively silent, which lets callers assert
    both that a cue landed and that a dropout really happened.
    """
    pcm = _decode_pcm(path)
    first = int(max(0.0, window[0]) * SAMPLE_RATE)
    last = min(len(pcm), int(max(0.0, window[1]) * SAMPLE_RATE))
    if last <= first:
        return None
    chunk = pcm[first:last]
    peak = int(np.argmax(np.abs(chunk)))
    if abs(int(chunk[peak])) < 100:  # below roughly -50 dBFS: treat as silence
        return None
    return (first + peak) / SAMPLE_RATE


def make_click_track(tmp_path: Path, interval: float, count: int) -> Path:
    """Write a WAV with ``count`` 20 ms clicks spaced ``interval`` seconds apart."""
    out = Path(tmp_path) / "clicks.wav"
    duration = interval * count
    expression = (
        f"aevalsrc='0.7*sin(2*PI*900*t)*if(lt(mod(t,{interval}),0.02),1,0)'"
        f":s={SAMPLE_RATE}:d={duration}"
    )
    result = _ffmpeg("-f", "lavfi", "-i", expression, "-c:a", "pcm_s16le", str(out))
    if result.returncode != 0 or not out.exists():
        raise AssertionError(f"Could not build click track: {result}")
    return out


def make_silence(tmp_path: Path, seconds: float) -> Path:
    """Write ``seconds`` of digital silence as a mono WAV."""
    out = Path(tmp_path) / "silence.wav"
    result = _ffmpeg("-f", "lavfi", "-i", f"anullsrc=r={SAMPLE_RATE}:cl=mono",
                     "-t", str(seconds), "-c:a", "pcm_s16le", str(out))
    if result.returncode != 0 or not out.exists():
        raise AssertionError(f"Could not build silence: {result}")
    return out


@functools.lru_cache(maxsize=1)
def source_video() -> Path:
    """A cached, short low-resolution test clip with a tone audio track.

    Long enough (72 s) to cover the 14 s + 55 s source window used by the
    GIMBA dropout test while staying cheap to generate and decode.
    """
    _FIXTURES.mkdir(parents=True, exist_ok=True)
    out = _FIXTURES / "source_video.mp4"
    if not out.exists():
        result = _ffmpeg(
            "-f", "lavfi", "-i", "testsrc=size=320x180:rate=5",
            "-f", "lavfi", "-i", f"sine=frequency=440:sample_rate={SAMPLE_RATE}",
            "-t", "72", "-c:v", "libx264", "-preset", "ultrafast",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(out),
        )
        if result.returncode != 0 or not out.exists():
            raise AssertionError(f"Could not build source video: {result}")
    return out


@functools.lru_cache(maxsize=1)
def mixed_audio() -> Path:
    """A cached 10 s tone WAV used as a stand-in final mix."""
    _FIXTURES.mkdir(parents=True, exist_ok=True)
    out = _FIXTURES / "mixed_audio.wav"
    if not out.exists():
        result = _ffmpeg("-f", "lavfi", "-i",
                         f"sine=frequency=330:sample_rate={SAMPLE_RATE}:duration=10",
                         "-c:a", "pcm_s16le", str(out))
        if result.returncode != 0 or not out.exists():
            raise AssertionError(f"Could not build mixed audio: {result}")
    return out


class ParseCaptionsTests(unittest.TestCase):
    def test_first_card_uses_line_after_stage_direction(self):
        cards = parse_captions(ROOT / "scripts/jollof_short.md")
        assert cards[0].start == 0.0
        assert cards[0].text == (
            "Four names. One table. And a plate of jollof that's about to travel "
            "further than the budget."
        )

    def test_editor_notes_and_headings_are_excluded(self):
        cards = parse_captions(ROOT / "scripts/gimba_short.md")
        assert all("proof:" not in c.text.lower() for c in cards)
        assert all("word count" not in c.text.lower() for c in cards)
        assert all(not c.text.startswith("#") for c in cards)

    def test_final_line_is_a_caption_card(self):
        for name in ("jollof_short.md", "gimba_short.md", "4sho_short.md"):
            cards = parse_captions(ROOT / "scripts" / name)
            assert cards[-1].text == "MainStay. New music, with context."
            assert cards[-1].start > 40.0

    def test_named_cards_exist_at_expected_times(self):
        gimba = {c.start: c.text for c in parse_captions(ROOT / "scripts/gimba_short.md")}
        assert "Two hundred and sixty-four views" in gimba[32.0]
        four = {c.start: c.text for c in parse_captions(ROOT / "scripts/4sho_short.md")}
        assert "algorithm's asleep" in four[34.0]


class BeatDetectionTests(unittest.TestCase):
    def test_detects_regular_click_track(self):
        with tempfile.TemporaryDirectory() as tmp_path:
            wav = make_click_track(Path(tmp_path), interval=0.5, count=8)
            beats = detect_beats(wav)
            assert len(beats) >= 6
            for expected, actual in zip([i * 0.5 for i in range(6)], beats[:6]):
                assert abs(actual - expected) < 0.08

    def test_silence_has_no_beats(self):
        with tempfile.TemporaryDirectory() as tmp_path:
            wav = make_silence(Path(tmp_path), seconds=2)
            assert detect_beats(wav) == []


class SnapCaptionsTests(unittest.TestCase):
    def test_snap_prefers_nearer_beat_and_earlier_on_tie(self):
        cards = [Caption(0.12, "a"), Caption(0.88, "b")]
        snapped = snap_captions(cards, [0.0, 0.5, 1.0], max_shift=0.15)
        assert [c.start for c in snapped] == [0.0, 1.0]

    def test_snap_leaves_cards_beyond_max_shift_untouched(self):
        cards = [Caption(3.0, "a")]
        assert snap_captions(cards, [0.0, 0.5], 0.15)[0].start == 3.0


class SfxAndAudioTests(unittest.TestCase):
    def test_each_sfx_is_non_silent_and_short(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("clink", "taxi", "scratch", "drop"):
                p = make_sfx(name, Path(tmp) / f"{name}.wav")
                assert p.exists()
                assert 0.05 <= probe_duration(p) <= 1.5
                assert probe_mean_volume(p) > -60  # dB, not silence

    def test_gimba_dropout_is_silent_only_between_32_and_38(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = build_audio(source_video(), 14.0, 55.0, [], True, Path(tmp) / "mix.wav")
            assert -70 < probe_mean_volume(out, start=30.0, end=31.5) < 0
            assert probe_mean_volume(out, start=33.0, end=37.0) < -60
            assert -70 < probe_mean_volume(out, start=39.0, end=40.5) < 0

    def test_sfx_cues_are_placed_at_their_caption_times(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = build_audio(source_video(), 18.0, 20.0, [(5.0, "scratch")], False,
                              Path(tmp) / "cue.wav")
            assert probe_peak_time(out, window=(4.8, 5.5)) is not None

    def test_cue_changes_audio_only_at_its_caption_time(self):
        # The probe above cannot fail here: source_video()'s tone is already
        # above its threshold. Compare the mix against a no-cue mix instead.
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            src = source_video()
            with_cue = build_audio(src, 18.0, 20.0, [(5.0, "scratch")], False,
                                   tmp / "with.wav")
            without = build_audio(src, 18.0, 20.0, [], False, tmp / "without.wav")
            delta = np.abs(_decode_pcm(with_cue).astype(np.float64)
                           - _decode_pcm(without).astype(np.float64))

            def rms(window: np.ndarray) -> float:
                if window.size == 0:
                    return 0.0
                return float(np.sqrt(np.mean((window / 32768.0) ** 2)))

            cue = rms(delta[int(4.8 * SAMPLE_RATE):int(5.5 * SAMPLE_RATE)])
            before = rms(delta[:int(4.0 * SAMPLE_RATE)])
            after = rms(delta[int(8.0 * SAMPLE_RATE):int(12.0 * SAMPLE_RATE)])
            assert cue > 0.01, f"scratch cue missing at 5 s (delta={cue})"
            assert before < 1e-4, f"cue leaked before 5 s (delta={before})"
            assert after < 1e-4, f"cue leaked after 5 s (delta={after})"


class OverlayRenderingTests(unittest.TestCase):
    def test_overlay_is_canvas_sized_and_has_panel(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = render_overlay(Caption(0.0, "Four names. One table."), 0,
                               Path(tmp) / "0.png")
            img = Image.open(p)
            self.assertEqual(img.size, (1080, 1920))
            self.assertEqual(img.mode, "RGBA")
            self.assertGreater(img.getpixel((80, 700))[3], 0)

    def test_long_caption_wraps_within_canvas(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = render_overlay(Caption(0.0, "A very long caption " * 12), 1,
                               Path(tmp) / "1.png")
            img = Image.open(p)
            self.assertIsNotNone(img.getbbox())
            self.assertLessEqual(img.getbbox()[3], 1920)


class ShortBuildTests(unittest.TestCase):
    def test_short_config_matches_spec(self):
        w50 = [s for s in SHORTS if s.slug in {"jollof", "gimba", "4sho"}]
        assert [s.slug for s in w50] == ["jollof", "gimba", "4sho"]
        assert [s.start for s in w50] == [18.0, 14.0, 8.0]
        w51 = [s for s in SHORTS if s.slug in {"gino", "mack", "zis"}]
        assert [s.slug for s in w51] == ["gino", "mack", "zis"]
        assert all(s.script.exists() and s.source.exists() for s in SHORTS)

    def test_build_short_produces_vertical_mp4(self):
        with tempfile.TemporaryDirectory() as tmp:
            short = Short("test", ROOT / "scripts/jollof_short.md", source_video(),
                          0.0, [], {})
            cards = [Caption(0.0, "Four names. One table."),
                     Caption(5.0, "MainStay. New music, with context.")]
            out = build_short(short, cards, mixed_audio(), out_dir=Path(tmp))
            assert out.exists()
            assert probe_duration(out) > 5.0
            assert probe_video_size(out) == (1080, 1920)


if __name__ == "__main__":
    unittest.main()
