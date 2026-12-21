"""Render the MainStay TV video thumbnails.

Two crops per video, from one real frame each:
    design/thumbnails/<slug>/yt-1280x720.png     YouTube (landscape)
    design/thumbnails/<slug>/cover-1080x1920.png TikTok / Reels / Shorts cover

The landscape card is the DESIGN.md YouTube composition: photograph full-bleed,
left-weighted ink scrim, brand lockup top-left, hairline series tag top-right,
blue rule and display type bottom-left.

The portrait cover keeps the same language as the cuts: ink field, the full
16:9 frame in a 1080x608 band (no hard vertical crop), artist lockup above,
hook below.

Run:
    python tools/make_video_thumbnails.py
    python tools/make_video_thumbnails.py --only 4sho
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "design", "thumbnails")
FONT_DIR = os.path.join(ROOT, "design", "spotlights", "ara-africa", "assets", "fonts")


def find_ffmpeg() -> str:
    """$FFMPEG, then PATH, then the WinGet package tree."""
    env = os.environ.get("FFMPEG")
    if env:
        return env
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages")
    if os.path.isdir(base):
        for root, _, files in os.walk(base):
            if "ffmpeg.exe" in files:
                return os.path.join(root, "ffmpeg.exe")
    raise SystemExit("ffmpeg not found: set FFMPEG or install it on PATH")

INK = (17, 24, 39)
WHITE = (255, 255, 255)
SLATE = (203, 213, 225)
BLUE = (37, 99, 235)
HAIR = (255, 255, 255, 108)

LAND_W, LAND_H = 1280, 720
PORT_W, PORT_H = 1080, 1920
BAND_H = 608
BAND_Y = 480

CARDS = [
    {
        "slug": "ara-africa-5-songs",
        "source": os.path.join(
            ROOT, "Content-data", "ara-africa", "research", "hAtj86ln-YY", "video.mkv"
        ),
        "at": 14.0,
        "artist": "ARA AFRICA",
        "display": [("5 SONGS.", SLATE), ("5 MOODS.", WHITE)],
        "tag": "ARTIST SPOTLIGHT",
        "zoom": 1.08,
        "focus": (0.58, 0.42),
    },
    {
        "slug": "patrickxxlee-2017",
        "source": os.path.join(ROOT, "research", "TYzS7dYQzxo", "video.mp4"),
        "at": 44.5,
        "artist": "PATRICKXXLEE",
        "display": [("THIS NOT", SLATE), ("2017", WHITE)],
        "tag": "SONG BREAKDOWN",
        "zoom": 1.12,
        "focus": (0.46, 0.55),
    },
    {
        "slug": "flow-jones-jr-4sho",
        "source": os.path.join(ROOT, "research", "kOcDw_soA4w", "video.mp4"),
        "at": 34.0,
        "artist": "FLOW JONES JR.  /  4SHO",
        "display": [("THE VERSE", SLATE), ("STOLE IT", WHITE)],
        "tag": "SONG BREAKDOWN",
        "zoom": 1.30,
        "focus": (0.58, 0.32),
    },
]


def font(size: int, weight: int = 900) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(FONT_DIR, f"Archivo-{weight}.ttf"), size)


def tracked_width(text: str, f, tracking: float) -> float:
    return sum(f.getlength(ch) for ch in text) + tracking * max(0, len(text) - 1)


def fit_tracked(lines, size: int, max_w: float, weight: int = 900) -> int:
    while size > 30:
        f = font(size, weight)
        tracking = -size * 0.02
        if max(tracked_width(t, f, tracking) for t, _ in lines) <= max_w:
            return size
        size -= 2
    return size


def draw_tracked(d, x: float, baseline: float, text: str, f, tracking: float,
                 fill) -> None:
    for ch in text:
        d.text((x, baseline), ch, font=f, fill=fill, anchor="ls")
        x += f.getlength(ch) + tracking


def lockup(d, x: int, y: int, size: int = 20, square: int = 15) -> None:
    d.rectangle([x, y, x + square, y + square], fill=BLUE)
    f = font(size, 700)
    draw_tracked(d, x + square + 16, y + square + 5, "MAINSTAY TV", f,
                 size * 0.15, WHITE)


def series_tag(d, right: int, top: int, text: str, size: int = 17) -> None:
    f = font(size, 700)
    tracking = size * 0.15
    tw = tracked_width(text, f, tracking)
    pad_x, pad_y = 13, 8
    box = [right - tw - 2 * pad_x, top, right, top + size + 2 * pad_y]
    d.rectangle(box, outline=HAIR, width=1)
    draw_tracked(d, box[0] + pad_x, box[3] - pad_y - 1, text, f, tracking, WHITE)


def horizontal_scrim(img: Image.Image, stops) -> None:
    """Left-weighted ink gradient. stops = [(x_fraction, alpha), ...]"""
    w, h = img.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for x in range(w):
        t = x / (w - 1)
        a = stops[-1][1]
        for i in range(len(stops) - 1):
            x0, a0 = stops[i]
            x1, a1 = stops[i + 1]
            if x0 <= t <= x1:
                local = (t - x0) / max(1e-6, x1 - x0)
                a = a0 + (a1 - a0) * local
                break
        d.line([(x, 0), (x, h)], fill=INK + (int(a),))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def crop_cover(img: Image.Image, w: int, h: int, zoom: float, focus) -> Image.Image:
    iw, ih = img.size
    scale = max(w / iw, h / ih) * zoom
    nw, nh = int(round(iw * scale)), int(round(ih * scale))
    resized = img.resize((nw, nh), Image.LANCZOS)
    left = int(round(focus[0] * nw - w / 2))
    top = int(round(focus[1] * nh - h / 2))
    left = max(0, min(nw - w, left))
    top = max(0, min(nh - h, top))
    return resized.crop((left, top, left + w, top + h))


def plate(card) -> str:
    folder = os.path.join(OUT, card["slug"])
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "plate.jpg")
    if not os.path.exists(path):
        proc = subprocess.run([
            find_ffmpeg(), "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{card['at']:.2f}", "-i", card["source"],
            "-frames:v", "1", "-q:v", "2", path,
        ], capture_output=True, text=True)
        if proc.returncode != 0:
            print(proc.stderr[-800:])
            raise SystemExit(1)
    return path


def landscape(card, img: Image.Image) -> Image.Image:
    canvas = crop_cover(img, LAND_W, LAND_H, card["zoom"], card["focus"])
    canvas = horizontal_scrim(canvas, [(0.0, 246), (0.30, 214), (0.62, 0), (1.0, 0)])

    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, 9, LAND_H], fill=BLUE)
    lockup(d, 64, 50)
    series_tag(d, LAND_W - 62, 46, card["tag"])

    lines = card["display"]
    size = fit_tracked(lines, 116, 660)
    f = font(size, 900)
    lead = int(round(size * 1.0))
    bottom = 596
    top = bottom - lead * (len(lines) - 1)

    artist_f = font(38, 400)
    draw_tracked(d, 88, 664, card["artist"], artist_f, 38 * 0.02, SLATE)

    cap = f.getbbox("H")[3]
    d.rectangle([56, top - cap - 34, 62, bottom + 12], fill=BLUE)
    for i, (text, fill) in enumerate(lines):
        draw_tracked(d, 88, top + i * lead, text, f, -size * 0.02, fill)
    return canvas


def portrait(card, img: Image.Image) -> Image.Image:
    canvas = Image.new("RGB", (PORT_W, PORT_H), INK)
    band = img.resize((PORT_W, BAND_H), Image.LANCZOS)
    canvas.paste(band, (0, BAND_Y))

    d = ImageDraw.Draw(canvas)
    lockup(d, 76, 78, size=22)
    series_tag(d, PORT_W - 76, 74, card["tag"], size=18)

    artist_f = font(64, 900)
    draw_tracked(d, 96, 330, card["artist"], artist_f, -64 * 0.02, WHITE)
    d.rectangle([56, 276, 62, 342], fill=BLUE)

    lines = card["display"]
    size = fit_tracked(lines, 150, 900)
    f = font(size, 900)
    lead = int(round(size * 1.0))
    bottom = 1620
    top = bottom - lead * (len(lines) - 1)

    cap = f.getbbox("H")[3]
    d.rectangle([56, top - cap - 34, 62, bottom + 12], fill=BLUE)
    for i, (text, fill) in enumerate(lines):
        draw_tracked(d, 96, top + i * lead, text, f, -size * 0.02, fill)
    return canvas


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="slug substring to render")
    args = ap.parse_args()

    for card in CARDS:
        if args.only and args.only not in card["slug"]:
            continue
        folder = os.path.join(OUT, card["slug"])
        src = Image.open(plate(card)).convert("RGB")

        land = landscape(card, src)
        land_path = os.path.join(folder, "yt-1280x720.png")
        land.save(land_path, "PNG")

        port = portrait(card, src)
        port_path = os.path.join(folder, "cover-1080x1920.png")
        port.save(port_path, "PNG")

        print("wrote", card["slug"])


if __name__ == "__main__":
    main()
