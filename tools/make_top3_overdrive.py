"""Overdrive pass for the 2026-W50 weekly Top 3.

Creates cinematic chapter-stamp reveals before the same 25-second source excerpts,
while preserving the approved track order and source files:
  16:9: top3-2026-W50-overdrive.mp4
  9:16: top3-2026-W50-overdrive-vertical.mp4

Run: python tools/make_top3_overdrive.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / ".tools_cache" / "top3_overdrive"
OUT = ROOT / "Content-data" / "top3" / "2026-W50"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FONT_DIR = Path(r"C:\Windows\Fonts")

NAVY = (11, 31, 58)
BLUE = (37, 99, 235)
BLUE_SOFT = (111, 168, 255)
WHITE = (255, 255, 255)
BODY = (203, 213, 225)
MUTED = (143, 168, 196)

TRACKS = [
    dict(pos=3, title="GIMBA", artist="Hurricane Dan Fischer",
         src="research/Lmv6iRh-LUc/video.mp4", start=14),
    dict(pos=2, title="4Sho", artist="Flow Jones Jr. ft. Yung Tyran",
         src="research/kOcDw_soA4w/video.mp4", start=8),
    dict(pos=1, title="Jollof", artist="G-TECH 2bit, Priddy Ugly, Giftinperson & Roiii",
         src="research/tBSL3i7DSmI/video.mp4", start=18),
]


def font(name: str, size: int):
    return ImageFont.truetype(str(FONT_DIR / name), size)


def stamp_card(track: dict, w: int, h: int) -> Path:
    img = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(img)

    vertical = h > w
    sx = 72 if vertical else 64
    top = 120 if vertical else 54

    d.rectangle((0, 0, w, 14 if vertical else 10), fill=BLUE)

    if vertical:
        d.text((sx, top), "MAINSTAY", font=font("segoeuib.ttf", 28), fill=BLUE_SOFT)
        d.rectangle((sx, 210, sx + 108, 218), fill=BLUE)
        d.text((sx, 290), f"0{track['pos']}", font=font("ariblk.ttf", 240), fill=BLUE)
        d.text((sx, 620), track["title"], font=font("ariblk.ttf", 112), fill=WHITE)
        d.text((sx, 760), track["artist"], font=font("segoeui.ttf", 38), fill=BODY)
        d.text((sx, h - 150), "MAINSTAY TV", font=font("segoeuib.ttf", 24), fill=MUTED)
    else:
        d.text((sx, top), "MAINSTAY  ·  WEEKLY TOP 3", font=font("segoeuib.ttf", 21), fill=BLUE_SOFT)
        d.rectangle((sx, 268, sx + 120, 274), fill=BLUE)
        d.text((sx - 6, 88), f"0{track['pos']}", font=font("ariblk.ttf", 148), fill=BLUE)
        d.text((390, 208), track["title"], font=font("ariblk.ttf", 82), fill=WHITE)
        d.text((396, 320), track["artist"], font=font("segoeui.ttf", 30), fill=BODY)
        d.text((390, 390), "WEEK 50", font=font("segoeuib.ttf", 22), fill=MUTED)

    path = BUILD / f"stamp-{w}-{track['pos']}.png"
    img.save(path)
    return path


def run(args):
    r = subprocess.run(args, capture_output=True, text=True, errors="ignore")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg failed:\n" + "\n".join(r.stderr.splitlines()[-25:]))


def encode_card(png: Path, seconds: float, out: Path):
    run([
        FFMPEG, "-y", "-loop", "1", "-framerate", "25", "-t", str(seconds), "-i", str(png),
        "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-r", "25", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out),
    ])


def encode_track(track: dict, stamp: Path, out: Path, stamp_seconds: float, vertical: bool):
    duration = 23.5

    if vertical:
        vf = (
            "[0:v]split=2[a][b];"
            "[b]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,"
            "gblur=sigma=16,scale=1080:1920:flags=bicubic,eq=brightness=-0.14:saturation=0.82[bg];"
            "[a]scale=1080:608:flags=lanczos,setsar=1[fg];"
            "[bg][fg]overlay=0:470[base];"
            "[base]fade=t=in:st=0:d=0.22,fade=t=out:st=23.08:d=0.42,format=yuv420p[v]"
        )
    else:
        vf = (
            "[0:v]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,"
            "fps=25,format=yuv420p,fade=t=in:st=0:d=0.22,fade=t=out:st=23.08:d=0.42[v]"
        )

    stamp_out = BUILD / f"{out.stem}-stamp.mp4"
    encode_card(stamp, stamp_seconds, stamp_out)

    footage_out = out
    af = "loudnorm=I=-14:TP=-2.5:LRA=11,afade=t=in:st=0:d=0.5,afade=t=out:st=23.0:d=0.5"
    run([
        FFMPEG, "-y", "-ss", str(track["start"]), "-t", str(duration), "-i", str(ROOT / track["src"]),
        "-filter_complex", vf,
        "-map", "[v]", "-map", "0:a:0", "-af", af,
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "25",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(footage_out),
    ])

    return stamp_out, footage_out


def intro_card(w: int, h: int, vertical: bool) -> Path:
    img = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 14 if vertical else 10), fill=BLUE)
    if vertical:
        d.text((72, 120), "MAINSTAY  ·  WEEKLY TOP 3", font=font("segoeuib.ttf", 26), fill=BLUE_SOFT)
        d.text((66, 260), "TOP", font=font("ariblk.ttf", 210), fill=WHITE)
        d.text((550, 260), "3", font=font("ariblk.ttf", 210), fill=BLUE)
        d.text((72, 760), "SA HIP-HOP", font=font("ariblk.ttf", 58), fill=WHITE)
        d.text((72, 840), "WEEK 50", font=font("segoeuib.ttf", 30), fill=MUTED)
    else:
        d.text((64, 54), "MAINSTAY  ·  WEEKLY TOP 3", font=font("segoeuib.ttf", 21), fill=BLUE_SOFT)
        d.text((58, 88), "TOP", font=font("ariblk.ttf", 148), fill=WHITE)
        d.text((410, 88), "3", font=font("ariblk.ttf", 148), fill=BLUE)
        d.text((64, 300), "SA HIP-HOP", font=font("ariblk.ttf", 44), fill=WHITE)
        d.text((64, 362), "WEEK 50", font=font("segoeuib.ttf", 22), fill=MUTED)
    path = BUILD / f"intro-{w}.png"
    img.save(path)
    return path


def outro_card(w: int, h: int, vertical: bool) -> Path:
    img = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 14 if vertical else 10), fill=BLUE)
    if vertical:
        d.text((72, 260), "NEW", font=font("ariblk.ttf", 150), fill=WHITE)
        d.text((72, 430), "TOP 3", font=font("ariblk.ttf", 150), fill=WHITE)
        d.text((72, 600), "EVERY WEEK", font=font("ariblk.ttf", 150), fill=BLUE)
        d.text((72, 820), "Full tracks in the description.", font=font("segoeui.ttf", 38), fill=BODY)
        d.text((72, h - 150), "@mainstay", font=font("segoeuib.ttf", 28), fill=MUTED)
    else:
        d.text((64, 96), "NEW TOP 3", font=font("ariblk.ttf", 104), fill=WHITE)
        d.text((64, 224), "EVERY WEEK", font=font("ariblk.ttf", 104), fill=BLUE)
        d.text((64, 356), "Full tracks in the description.", font=font("segoeui.ttf", 32), fill=BODY)
        d.text((64, 654), "@mainstay", font=font("segoeui.ttf", 26), fill=MUTED)
    path = BUILD / f"outro-{w}.png"
    img.save(path)
    return path


def build(vertical: bool):
    BUILD.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)

    w, h = (1080, 1920) if vertical else (1280, 720)
    parts = []

    intro_png = intro_card(w, h, vertical)
    intro = BUILD / f"intro-{w}.mp4"
    encode_card(intro_png, 5.0, intro)
    parts.append(intro)

    stamp_seconds = 1.5
    for i, track in enumerate(TRACKS, 1):
        stamp_png = stamp_card(track, w, h)
        stamp = BUILD / f"stamp-{w}-{track['pos']}.mp4"
        encode_card(stamp_png, stamp_seconds, stamp)
        footage = BUILD / f"footage-{w}-{i}.mp4"
        _, _ = encode_track(track, stamp_png, footage, stamp_seconds, vertical)
        parts.extend([stamp, footage])

    outro_png = outro_card(w, h, vertical)
    outro = BUILD / f"outro-{w}.mp4"
    encode_card(outro_png, 6.0, outro)
    parts.append(outro)

    listing = BUILD / f"concat-overdrive-{w}.txt"
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")

    suffix = "-overdrive-vertical" if vertical else "-overdrive"
    final = OUT / f"top3-2026-W50{suffix}.mp4"
    run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
         "-c", "copy", "-movflags", "+faststart", str(final)])
    print(f"saved {final}")


if __name__ == "__main__":
    build(vertical=False)
    build(vertical=True)
