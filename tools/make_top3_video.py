"""Build the weekly YouTube Top 3 video from the studied source videos.

Edit WEEK / TRACKS below, then run:
    python tools/make_top3_video.py

Order is the countdown order (3 -> 2 -> 1), which is not the same as the package
ranking stored in agent/mainstay.db.

Sources are the research downloads in research/<video-id>/video.mp4 (gitignored).
Output: Content-data/top3/<WEEK>/top3-<WEEK>.mp4
"""
from __future__ import annotations
import os
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / ".tools_cache" / "top3"
FONT_DIR = Path(os.environ.get("MAINSTAY_FONT_DIR", ROOT / "design/spotlights/ara-africa/assets/fonts"))
FONT_ALIASES = {
    "ariblk.ttf": "Archivo-900.ttf",
    "segoeuib.ttf": "Archivo-700.ttf",
    "segoeui.ttf": "Archivo-400.ttf",
}
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

NAVY = (11, 31, 58)
BLUE = (37, 99, 235)
BLUE_SOFT = (111, 168, 255)
WHITE = (255, 255, 255)
BODY = (201, 214, 229)
MUTED = (143, 168, 196)

WEEK = "2026-W51"
DISPLAY_WEEK = "WEEK 51"
CATEGORY = "SA HIP-HOP"
SEGMENT_SECONDS = 25
INTRO_SECONDS = 5
OUTRO_SECONDS = 6

# Countdown order: worst/bottom first, number one last.
TRACKS = [
    dict(pos=3, title="Deep In My Heart", artist="ZIS & The Curator",
         src="research/cxVWKLM7QjA/video.mp4", start=8),
    dict(pos=2, title="Time O’clock", artist="MACK.",
         src="research/31NhhaS12DU/video.mp4", start=16),
    dict(pos=1, title="Crash Out Like Ye", artist="Gino Luka",
         src="research/bSFHXYu2Rnk/video.mp4", start=0),
]


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONT_DIR / name
    if not path.exists():
        path = FONT_DIR / FONT_ALIASES.get(name, name)
    return ImageFont.truetype(str(path), size)


def tracked(draw, xy, text, fnt, fill, tracking=3.0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


def wrap(draw, text, fnt, max_width):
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


def card(kind: str) -> Path:
    """Render a full-frame card (intro / outro)."""
    img = Image.new("RGB", (1280, 720), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 10, 720], fill=BLUE)
    tracked(d, (64, 54), "MAINSTAY  ·  WEEKLY TOP 3", font("segoeuib.ttf", 21), BLUE_SOFT, 3.2)
    d.rectangle([64, 268, 184, 274], fill=BLUE)

    if kind == "intro":
        tf = font("ariblk.ttf", 148)
        d.text((58, 88), "TOP", font=tf, fill=WHITE)
        d.text((58 + d.textlength("TOP", font=tf) + 26, 88), "3", font=tf, fill=BLUE)
        d.text((64, 300), CATEGORY, font=font("ariblk.ttf", 44), fill=WHITE)
        tracked(d, (64, 362), DISPLAY_WEEK, font("segoeuib.ttf", 22), MUTED, 3.0)
        tracked(d, (64, 404), "NEW TOP 3 EVERY WEEK", font("segoeuib.ttf", 17), MUTED, 2.4)
    else:
        d.text((64, 96), "NEW TOP 3", font=font("ariblk.ttf", 104), fill=WHITE)
        d.text((64, 224), "EVERY WEEK", font=font("ariblk.ttf", 104), fill=BLUE)
        d.text((64, 356), "Full tracks in the description.", font=font("segoeui.ttf", 32), fill=BODY)
        tracked(d, (64, 410), "MAINSTAY  ·  @MAINSTAY", font("segoeuib.ttf", 20), BLUE_SOFT, 2.6)

    d.text((64, 654), "@mainstay", font=font("segoeui.ttf", 26), fill=MUTED)
    path = BUILD / f"{kind}.png"
    img.save(path)
    return path


def lower_third(pos: int, title: str, artist: str) -> Path:
    """Render a transparent lower-third overlay."""
    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    title_font = font("ariblk.ttf", 34)
    artist_font = font("segoeui.ttf", 19)
    while probe.textlength(artist, font=artist_font) > 500 and artist_font.size > 15:
        artist_font = font("segoeui.ttf", artist_font.size - 1)

    text_w = max(probe.textlength(title, font=title_font),
                 probe.textlength(artist, font=artist_font))
    panel_w = int(min(max(text_w + 170, 420), 760))
    x, y, h = 56, 548, 120

    img = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([x, y, x + panel_w, y + h], fill=(11, 31, 58, 220))
    d.rectangle([x, y, x + 8, y + h], fill=BLUE)
    d.text((x + 26, y + 34), f"0{pos}", font=font("segoeuib.ttf", 36), fill=BLUE_SOFT)
    d.text((x + 112, y + 24), title, font=title_font, fill=WHITE)
    d.text((x + 112, y + 72), artist, font=artist_font, fill=BODY)

    path = BUILD / f"lower-{pos}.png"
    img.save(path)
    return path


def run(args: list[str]):
    r = subprocess.run(args, capture_output=True, text=True, errors="ignore")
    if r.returncode != 0:
        tail = "\n".join(r.stderr.splitlines()[-25:])
        raise RuntimeError(f"ffmpeg failed:\n{tail}")


def encode_card(png: Path, seconds: float, out: Path):
    run([
        FFMPEG, "-y", "-loop", "1", "-framerate", "25", "-t", str(seconds), "-i", str(png),
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
        "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", "25",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", str(out),
    ])


def encode_track(track: dict, out: Path):
    overlay = lower_third(track["pos"], track["title"], track["artist"])
    d = SEGMENT_SECONDS
    vf = (
        f"[0:v]scale=1280:720:force_original_aspect_ratio=increase,"
        f"crop=1280:720,fps=25,format=yuv420p[base];"
        f"[base][1:v]overlay=0:0,"
        f"fade=t=in:st=0:d=0.3,fade=t=out:st={d - 0.4}:d=0.4[v]"
    )
    af = (
        f"loudnorm=I=-14:TP=-2.5:LRA=11,"
        f"afade=t=in:st=0:d=0.5,afade=t=out:st={d - 0.5}:d=0.5"
    )
    run([
        FFMPEG, "-y",
        "-ss", str(track["start"]), "-t", str(d), "-i", str(ROOT / track["src"]),
        "-loop", "1", "-framerate", "25", "-t", str(d), "-i", str(overlay),
        "-filter_complex", vf,
        "-map", "[v]", "-map", "0:a:0", "-af", af,
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", "25",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", str(out),
    ])


def preflight() -> None:
    """Stop before creating folders or running FFmpeg if any source clip is missing."""
    missing = [ROOT / track["src"] for track in TRACKS if not (ROOT / track["src"]).is_file()]
    if missing:
        lines = ["Missing source clips:"]
        lines.extend(f"  - {path.relative_to(ROOT).as_posix()}" for path in missing)
        raise SystemExit("\n".join(lines))


def build():
    preflight()
    BUILD.mkdir(parents=True, exist_ok=True)
    out_dir = ROOT / "Content-data" / "top3" / WEEK
    out_dir.mkdir(parents=True, exist_ok=True)

    parts = []
    parts.append(BUILD / "00-intro.mp4")
    encode_card(card("intro"), INTRO_SECONDS, parts[0])

    for i, track in enumerate(TRACKS, start=1):
        seg = BUILD / f"{i:02d}-{track['pos']}.mp4"
        encode_track(track, seg)
        parts.append(seg)

    outro = BUILD / "99-outro.mp4"
    encode_card(card("outro"), OUTRO_SECONDS, outro)
    parts.append(outro)

    listing = BUILD / "concat.txt"
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")

    final = out_dir / f"top3-{WEEK}.mp4"
    run([
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
        "-c", "copy", "-movflags", "+faststart", str(final),
    ])
    print(f"saved {final}")
    return final


if __name__ == "__main__":
    build()
