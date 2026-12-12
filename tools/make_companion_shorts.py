"""Build the MainStay TV companion shorts from the artist-spotlight scripts."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import imageio_ffmpeg
import numpy as np

_MARKER = re.compile(r"^\[(\d+):(\d{2})\]")

_SAMPLE_RATE = 22050
_HOP_SECONDS = 0.01
_PEAK_RATIO = 1.3
_MIN_BEAT_GAP = 0.25
_SILENCE_FLOOR = 0.01  # ~ -40 dBFS; digital silence must never yield a beat


@dataclass(frozen=True)
class Caption:
    """One spoken caption card, keyed by its start time in seconds."""

    start: float
    text: str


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
