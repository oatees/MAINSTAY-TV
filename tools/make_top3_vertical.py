"""Build the weekly Top 3 as a native 9:16 vertical cut (TikTok / Reels / Shorts).

Edit WEEK / TRACKS below, then run:
    python tools/make_top3_vertical.py

Same source excerpts as tools/make_top3_video.py, re-laid out for portrait:
blurred full-frame background, the 16:9 excerpt centred, title above it and
the handle below. Output: Content-data/top3/<WEEK>/top3-<WEEK>-vertical.mp4
"""
from __future__ import annotations
import os
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / ".tools_cache" / "top3_vertical"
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

W, H = 1080, 1920
FRAME_W, FRAME_H = 1080, 608       # 16:9 excerpt at full width
FRAME_Y = 470                      # top of the excerpt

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


def fit(draw, text, name, max_width, start, minimum):
    size = start
    while size > minimum and draw.textlength(text, font=font(name, size)) > max_width:
        size -= 2
    return font(name, size)


def card(kind: str) -> Path:
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 14], fill=BLUE)
    tracked(d, (72, 120), "MAINSTAY  ·  WEEKLY TOP 3", font("segoeuib.ttf", 30), BLUE_SOFT, 4.0)
    d.rectangle([72, 720, 232, 728], fill=BLUE)

    if kind == "intro":
        tf = font("ariblk.ttf", 220)
        d.text((66, 220), "TOP", font=tf, fill=WHITE)
        d.text((66 + d.textlength("TOP", font=tf) + 34, 220), "3", font=tf, fill=BLUE)
        d.text((72, 770), CATEGORY, font=font("ariblk.ttf", 62), fill=WHITE)
        tracked(d, (72, 870), DISPLAY_WEEK, font("segoeuib.ttf", 32), MUTED, 4.0)
        tracked(d, (72, 930), "NEW TOP 3 EVERY WEEK", font("segoeuib.ttf", 24), MUTED, 3.0)
    else:
        d.text((72, 220), "NEW", font=font("ariblk.ttf", 150), fill=WHITE)
        d.text((72, 390), "TOP 3", font=font("ariblk.ttf", 150), fill=WHITE)
        d.text((72, 560), "EVERY WEEK", font=font("ariblk.ttf", 150), fill=BLUE)
        d.text((72, 800), "Full tracks in the description.", font=font("segoeui.ttf", 38), fill=BODY)
        tracked(d, (72, 870), "MAINSTAY  ·  @MAINSTAY", font("segoeuib.ttf", 26), BLUE_SOFT, 3.0)

    d.text((72, H - 120), "@mainstay", font=font("segoeui.ttf", 34), fill=MUTED)
    path = BUILD / f"{kind}.png"
    img.save(path)
    return path


def track_overlay(track: dict) -> Path:
    """Transparent 1080x1920 layer: title block above the excerpt, footer below."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    tracked(d, (72, 120), "MAINSTAY  ·  WEEKLY TOP 3", font("segoeuib.ttf", 26), BLUE_SOFT, 3.4)

    num = font("ariblk.ttf", 130)
    d.text((72, 180), f"0{track['pos']}", font=num, fill=BLUE)

    max_w = W - 144
    title_font = fit(d, track["title"], "ariblk.ttf", max_w, 96, 48)
    d.text((72, 320), track["title"], font=title_font, fill=WHITE)

    artist_font = font("segoeui.ttf", 36)
    y = 320 + title_font.size + 16
    for line in wrap(d, track["artist"], artist_font, max_w):
        d.text((72, y), line, font=artist_font, fill=BODY)
        y += 46

    # footer block, below the excerpt
    fy = FRAME_Y + FRAME_H + 70
    d.rectangle([72, fy, 232, fy + 8], fill=BLUE)
    tracked(d, (72, fy + 40), f"{CATEGORY}  ·  {DISPLAY_WEEK}", font("segoeuib.ttf", 30), MUTED, 3.0)
    d.text((72, fy + 110), "Full tracks in the description.", font=font("segoeui.ttf", 32), fill=BODY)
    d.text((72, H - 120), "@mainstay", font=font("segoeui.ttf", 34), fill=MUTED)

    path = BUILD / f"overlay-{track['pos']}.png"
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
    overlay = track_overlay(track)
    d = SEGMENT_SECONDS
    vf = (
        f"[0:v]split=2[a][b];"
        f"[b]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,"
        f"gblur=sigma=14,scale={W}:{H}:flags=bicubic,"
        f"eq=brightness=-0.12:saturation=0.85[bg];"
        f"[a]scale={FRAME_W}:{FRAME_H}:flags=lanczos,setsar=1[fg];"
        f"[bg][fg]overlay=0:{FRAME_Y}[base];"
        f"[base][1:v]overlay=0:0,"
        f"fade=t=in:st=0:d=0.3,fade=t=out:st={d - 0.4}:d=0.4,format=yuv420p[v]"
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

    final = out_dir / f"top3-{WEEK}-vertical.mp4"
    run([
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
        "-c", "copy", "-movflags", "+faststart", str(final),
    ])
    print(f"saved {final}")
    return final


if __name__ == "__main__":
    build()
