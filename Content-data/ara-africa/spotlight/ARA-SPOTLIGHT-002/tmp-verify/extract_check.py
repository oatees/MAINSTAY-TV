"""Extract verification frames from the final spotlight MP4 and build contact sheets."""
import os
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
HERE = os.path.join(ROOT, "Content-data", "ara-africa", "spotlight", "ARA-SPOTLIGHT-002")
OUT = os.path.join(HERE, "tmp-verify", "final_frames")
MP4 = os.path.join(HERE, "ara-africa-spotlight-3-songs-3-worlds-1080x1920.mp4")
FFMPEG = (r"C:\Users\otsil\AppData\Local\Microsoft\WinGet\Packages"
          r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
          r"\ffmpeg-9.1-full_build\bin\ffmpeg.exe")
FONT = os.path.join(ROOT, "design", "spotlights", "ara-africa", "assets", "fonts", "Archivo-700.ttf")

TIMES = [
    0.5, 3.0, 6.0, 9.5, 12.5, 15.0, 18.5, 21.0, 25.5, 28.8, 31.0, 35.5,
    37.8, 39.8, 42.0, 43.6, 45.2, 47.2, 48.6, 50.0, 53.0, 57.5, 61.0, 67.0,
    73.5, 79.0, 83.5, 87.0, 91.0, 94.0, 95.5, 98.5, 102.0, 106.0, 111.0, 113.5,
    116.0, 118.5, 121.0, 125.0, 127.4, 128.5, 131.0, 136.0, 140.5, 144.0, 147.5, 152.0,
    155.5, 160.5, 168.0, 174.0, 181.5, 187.0, 190.7, 192.0, 193.3, 196.0, 199.0, 202.0,
    204.2, 208.0, 212.5, 216.5, 220.0, 223.2,
]

os.makedirs(OUT, exist_ok=True)
font = ImageFont.truetype(FONT, 20)
thumb_w, thumb_h = 270, 480
label_h = 28
cols, rows = 4, 3
per_sheet = cols * rows

frames = []
for t in TIMES:
    p = os.path.join(OUT, f"t_{t:07.2f}.png")
    if not os.path.exists(p):
        subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", MP4,
                        "-frames:v", "1", "-vf", f"scale={thumb_w}:{thumb_h}:flags=lanczos",
                        "-update", "1", p], check=True)
    frames.append((t, p))

sheet_paths = []
for s in range(0, len(frames), per_sheet):
    chunk = frames[s:s + per_sheet]
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + label_h)), (11, 18, 32))
    dr = ImageDraw.Draw(sheet)
    for i, (t, p) in enumerate(chunk):
        x = (i % cols) * thumb_w
        y = (i // cols) * (thumb_h + label_h)
        sheet.paste(Image.open(p).convert("RGB"), (x, y + label_h))
        dr.rectangle([x, y, x + 92, y + label_h - 1], fill=(59, 140, 255))
        dr.text((x + 6, y + 3), f"{t:6.1f}s", fill=(11, 18, 32), font=font)
    sp = os.path.join(OUT, f"sheet_{s // per_sheet + 1}.jpg")
    sheet.save(sp, quality=90)
    sheet_paths.append(sp)
for sp in sheet_paths:
    print(sp)
