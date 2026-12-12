"""Build the MainStay TV companion shorts from the artist-spotlight scripts."""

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
FONT_DIR = Path(r"C:\Windows\Fonts")

NAVY = (11, 31, 58)
BLUE = (37, 99, 235)
BLUE_SOFT = (111, 168, 255)
WHITE = (255, 255, 255)
MUTED = (143, 168, 196)

CANVAS_W, CANVAS_H = 1080, 1920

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
        if gimba_dropout:
            music += ",volume='if(between(t,32,38),0,1)':eval=frame"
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

    return out


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a Windows system font by file name."""
    return ImageFont.truetype(str(FONT_DIR / name), size)


def tracked(draw, xy, text, fnt, fill, tracking=3.0):
    """Draw letter-spaced text; mirrors the Top-3 vertical overlay helper."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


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


def fit(draw, text, name, max_width, start, minimum):
    """Return the largest Arial Black font (stepping down by 2) that fits."""
    size = start
    while size > minimum and draw.textlength(text, font=font(name, size)) > max_width:
        size -= 2
    return font(name, size)


def render_overlay(caption: Caption, index: int, out: Path) -> Path:
    """Render one caption card as a transparent 1080x1920 RGBA PNG.

    The layer holds the branding slug, a small card number, a translucent navy
    panel with the caption text, and a tiny blue accent bar.  The text is white
    Arial Black, wrapped into a 920 px column and auto-shrunk to fit it.
    ``index`` is the zero-based card position, shown for easier editing.
    """
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGBA", (CANVAS_W, CANVAS_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Branding slug and accent bar near the top of the safe area.
    tracked(d, (72, 120), "MAINSTAY  ·  @MAINSTAY", font("segoeuib.ttf", 26),
            BLUE_SOFT, 3.4)
    d.rectangle([72, 176, 232, 184], fill=BLUE)
    d.text((240, 168), f"CARD {index + 1:02d}", font=font("segoeui.ttf", 24),
           fill=MUTED)

    # Caption panel in the upper-middle safe area, sized to the wrapped copy.
    text_x, text_w = 80, 920
    text_font = fit(d, caption.text, "ariblk.ttf", text_w, 96, 48)
    lines = wrap(d, caption.text, text_font, text_w)

    line_h = text_font.size + 18
    text_y = 656
    panel_bottom = min(CANVAS_H - 40, max(1000, text_y + len(lines) * line_h + 56))
    d.rounded_rectangle([56, 600, 1024, panel_bottom], radius=24,
                        fill=NAVY + (214,))
    for line in lines:
        d.text((text_x, text_y), line, font=text_font, fill=WHITE)
        text_y += line_h

    img.save(out)
    return out
