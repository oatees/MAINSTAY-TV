"""Build timestamp-labeled contact sheets from the three source videos."""
from __future__ import annotations

import os
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
HERE = os.path.join(ROOT, "Content-data", "ara-africa", "spotlight", "ARA-SPOTLIGHT-002", "tmp-verify")
RES = os.path.join(ROOT, "Content-data", "ara-africa", "research")
FFMPEG = (
    r"C:\Users\otsil\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
)
FONT = os.path.join(ROOT, "design", "spotlights", "ara-africa", "assets", "fonts", "Archivo-700.ttf")

VIDS = {"K": "hAtj86ln-YY", "M": "MpjVgZt7EvU", "B": "8PCruxdKVbw"}


def extract_frames(tag: str, step: float) -> list[tuple[float, str]]:
    vdir = os.path.join(HERE, f"f-{tag}")
    if os.path.isdir(vdir):
        shutil.rmtree(vdir)
    os.makedirs(vdir)
    src = os.path.join(RES, VIDS[tag], "video.mkv")
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", src, "-vf", f"fps=1/{step},scale=360:-2", "-q:v", "3",
         os.path.join(vdir, "f%04d.jpg")],
        check=True,
    )
    files = sorted(os.listdir(vdir))
    return [((i) * step, os.path.join(vdir, f)) for i, f in enumerate(files)]


def sheet(tag: str, step: float, t0: float, t1: float, cols: int, out: str) -> None:
    frames = [(t, p) for t, p in extract_frames(tag, step) if t0 <= t < t1]
    if not frames:
        return
    w, h = 360, 240
    im0 = Image.open(frames[0][1])
    h = im0.height
    label_h = 28
    rows = (len(frames) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * w, rows * (h + label_h)), (11, 18, 32))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(FONT, 20)
    for i, (t, p) in enumerate(frames):
        im = Image.open(p).resize((w, h))
        x = (i % cols) * w
        y = (i // cols) * (h + label_h)
        canvas.paste(im, (x, y))
        m, s = divmod(int(round(t)), 60)
        draw.rectangle([x, y + h, x + 86, y + h + label_h], fill=(59, 140, 255))
        draw.text((x + 6, y + h + 3), f"{m}:{s:02d}", fill=(11, 18, 32), font=font)
    canvas.save(os.path.join(HERE, out), quality=86)
    print(out, len(frames), canvas.size)


if __name__ == "__main__":
    # Badimo: every 1s for first 30s, then every 2s
    sheet("B", 1.0, 0, 30, 6, "B-1s-0-30.jpg")
    sheet("B", 2.0, 30, 131, 6, "B-2s-30-131.jpg")
    # Mosetsana: every 1s for first 32s, then every 2s
    sheet("M", 1.0, 0, 32, 6, "M-1s-0-32.jpg")
    sheet("M", 2.0, 32, 173, 6, "M-2s-32-173.jpg")
    # Kalahari: every 2s full length, plus every 1s 0-32
    sheet("K", 1.0, 0, 32, 6, "K-1s-0-32.jpg")
    sheet("K", 2.0, 32, 111, 6, "K-2s-32-111.jpg")
