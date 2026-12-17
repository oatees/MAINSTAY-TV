"""Generate the weekly YouTube Top 3 thumbnail (1280x720).

Text-only card in the Blue on Ink identity: ink #0B1220, accent blue #3B8CFF.
No source imagery is used.
Edit WEEK / DISPLAY_WEEK / CATEGORY / TRACKS for each episode, then run:
    python3 tools/make_top3_thumbnail.py

Output: brand/graphics/yt-top3-<WEEK>.png
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand" / "graphics"
FONT_PATH = Path(os.environ.get("MAINSTAY_FONT", "/tmp/fonts/Archivo.ttf"))
FONT_DIR = ROOT / "design/spotlights/ara-africa/assets/fonts"

WEEK = "2026-W51"
DISPLAY_WEEK = "WEEK 51"
CATEGORY = "SA HIP-HOP"
TRACKS = [
    ("Crash Out Like Ye", "Gino Luka"),
    ("Time O’clock", "MACK."),
    ("Deep In My Heart", "ZIS & The Curator"),
]

HANDLE = "@mainstaytv"

INK = (11, 18, 32)
BLUE = (59, 140, 255)
BLUE_SOFT = (156, 196, 255)
TEXT = (246, 248, 252)
BODY = (199, 211, 230)
MUTED = (131, 149, 176)
RULE = (34, 49, 74)

W, H = 1280, 720


def font(size: int, weight: int = 900, width: int = 100) -> ImageFont.FreeTypeFont:
    if FONT_PATH.exists():
        f = ImageFont.truetype(str(FONT_PATH), size)
        try:
            f.set_variation_by_axes([weight, width])
        except Exception:
            pass
        return f
    static = "Archivo-900.ttf" if weight >= 800 else "Archivo-700.ttf" if weight >= 600 else "Archivo-400.ttf"
    return ImageFont.truetype(str(FONT_DIR / static), size)


def tracked_width(text: str, fnt: ImageFont.FreeTypeFont, tracking: float) -> float:
    return sum(fnt.getlength(ch) for ch in text) + tracking * max(len(text) - 1, 0)


def tracked(draw, xy, text, fnt, fill, tracking=3.0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += fnt.getlength(ch) + tracking
    return x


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


def fit(draw, text, max_width, start, minimum, weight=900, width=100):
    size = start
    while size > minimum and draw.textlength(text, font=font(size, weight, width)) > max_width:
        size -= 2
    return font(size, weight, width)


def background(w: int, h: int) -> Image.Image:
    img = Image.new("RGB", (w, h), INK)
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    start = int(w * 0.48)
    span = max(w - start, 1)
    for x in range(start, w):
        t = (x - start) / span
        wd.line([(x, 0), (x, h)], fill=(*BLUE, int(30 * (t ** 1.3))))
    return Image.alpha_composite(img.convert("RGBA"), wash).convert("RGB")


def sticker(img: Image.Image, x: int, y: int, text: str, size: int = 20, angle: float = -4.0):
    """Draw a slightly rotated blue sticker tag with ink text."""
    fnt = font(size, 800)
    tracking = 2.2
    tw = tracked_width(text, fnt, tracking)
    pad_x, pad_y = 22, 12
    w = int(tw + pad_x * 2)
    h = int(size * 1.25 + pad_y * 2)
    margin = 24
    layer = Image.new("RGBA", (w + margin * 2, h + margin * 2), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rectangle([margin, margin, margin + w, margin + h], fill=BLUE)
    bbox = ld.textbbox((0, 0), text, font=fnt)
    ty = margin + (h - (bbox[3] - bbox[1])) / 2 - bbox[1]
    tracked(ld, (margin + pad_x, ty), text, fnt, INK, tracking)
    rotated = layer.rotate(angle, resample=Image.Resampling.BICUBIC, expand=False)
    img.paste(rotated, (x - margin, y - margin), rotated)


def lockup(draw, x: int, y: int, size: int, square: int):
    sq_y = y + int(size * 0.32)
    draw.rectangle([x, sq_y, x + square, sq_y + square], fill=BLUE)
    tracked(
        draw,
        (x + square + 14, y),
        "MAINSTAY  ·  WEEKLY TOP 3",
        font(size, 700),
        BLUE_SOFT,
        size * 0.16,
    )


def footer(draw, x: int, y: int, handle: str, size: int = 26):
    fnt = font(size, 500)
    draw.text((x + 24, y), handle, font=fnt, fill=MUTED)
    bbox = draw.textbbox((x + 24, y), handle, font=fnt)
    mid = (bbox[1] + bbox[3]) // 2
    sq = max(8, size // 3)
    draw.rectangle([x, mid - sq // 2, x + sq, mid + sq // 2], fill=BLUE)


def draw_thumbnail():
    img = background(W, H)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 11, H], fill=BLUE)
    left, right = 64, W - 64

    lockup(draw, left, 50, 20, 12)

    tf = font(148, 900)
    top = "TOP"
    top_x = left - 6
    draw.text((top_x, 86), top, font=tf, fill=TEXT)
    top_w = draw.textlength(top, font=tf)
    top_bbox = draw.textbbox((top_x, 86), top, font=tf)
    draw.text((top_x + top_w + 26, 86), "3", font=tf, fill=BLUE)

    rule_y = top_bbox[3] + 62
    draw.rectangle([left, rule_y, left + 120, rule_y + 6], fill=BLUE)

    cat_font = font(44, 900)
    cat_y = rule_y + 32
    draw.text((left, cat_y), CATEGORY, font=cat_font, fill=TEXT)
    cat_bbox = draw.textbbox((left, cat_y), CATEGORY, font=cat_font)

    sticker(img, left, cat_bbox[3] + 52, DISPLAY_WEEK, size=20)
    draw = ImageDraw.Draw(img)
    tracked(draw, (left, cat_bbox[3] + 52 + 58), "NEW TOP 3 EVERY WEEK",
            font(17, 700), MUTED, 2.4)

    # track list
    x = 660
    width = right - x
    y = 96
    for i, (title, artist) in enumerate(TRACKS, start=1):
        draw.text((x, y + 8), f"0{i}", font=font(22, 700), fill=BLUE_SOFT)
        title_font = fit(draw, title, width - 56, 46, 28)
        draw.text((x + 56, y), title, font=title_font, fill=TEXT)
        artist_font = font(21, 400)
        body_y = y + title_font.size + 10
        for line in wrap(draw, artist, artist_font, width - 56):
            draw.text((x + 56, body_y), line, font=artist_font, fill=BODY)
            body_y += 27
        if i < len(TRACKS):
            draw.line([(x, y + 174), (x + width, y + 174)], fill=RULE, width=2)
        y += 200

    footer(draw, left, H - 76, HANDLE, size=26)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"yt-top3-{WEEK}.png"
    img.save(path, "PNG", optimize=True)
    print(f"saved {path} ({W}x{H})")
    return path


if __name__ == "__main__":
    draw_thumbnail()
