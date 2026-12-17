"""Generate three accent mockups of the 1280x720 Top 3 card.

Same layout as tools/make_top3_thumbnail.py, so only colour and type feel change.
Font: Archivo variable (local path in TTF or FONT env). Run:
    python tools/make_accent_mockups.py
Output: design/mockups/accent-{lime-ink,orange-cream,blue-ink}.png
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "design" / "mockups"
FONT_PATH = Path(os.environ.get("MAINSTAY_FONT", "/tmp/fonts/Archivo.ttf"))

WEEK = "WEEK 50"
CATEGORY = "SA HIP-HOP"
TRACKS = [
    ("Jollof", "G-TECH 2bit, Priddy Ugly, Giftinperson & Roiii"),
    ("4Sho", "Flow Jones Jr. ft. Yung Tyran"),
    ("GIMBA", "Hurricane Dan Fischer"),
]
W, H = 1280, 720

OPTIONS = {
    "lime-ink": dict(
        ground=(13, 15, 12), accent=(198, 255, 58), soft=(214, 255, 130),
        text=(246, 248, 240), body=(196, 204, 186), muted=(130, 142, 120),
        rule=(38, 46, 32),
    ),
    "orange-cream": dict(
        ground=(244, 238, 224), accent=(255, 90, 31), soft=(255, 90, 31),
        text=(21, 19, 15), body=(74, 67, 53), muted=(122, 113, 97),
        rule=(214, 204, 184),
    ),
    "blue-ink": dict(
        ground=(11, 18, 32), accent=(59, 140, 255), soft=(156, 196, 255),
        text=(246, 248, 252), body=(199, 211, 230), muted=(131, 149, 176),
        rule=(34, 49, 74),
    ),
}


def font(size: int, weight: int):
    f = ImageFont.truetype(str(FONT_PATH), size)
    try:
        f.set_variation_by_axes([weight, 100])
    except Exception:
        pass
    return f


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


def fit(draw, text, max_width, start, minimum):
    size = start
    while size > minimum and draw.textlength(text, font=font(size, 900)) > max_width:
        size -= 2
    return font(size, 900)


def draw_card(key: str, c: dict):
    img = Image.new("RGB", (W, H), c["ground"])
    hash_draw = ImageDraw.Draw(img, "RGBA")

    # soft accent wash on the right, same device as the current card
    start = int(W * 0.52)
    for x in range(start, W):
        a = int(30 * (x - start) / (W - start))
        hash_draw.line([(x, 0), (x, H)], fill=(*c["accent"], a))

    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 10, H], fill=c["accent"])
    left = 64

    tracked(draw, (left, 54), "MAINSTAY  ·  WEEKLY TOP 3", font(21, 700), c["soft"], 3.2)

    tf = font(148, 900)
    draw.text((left - 6, 88), "TOP", font=tf, fill=c["text"])
    top_w = draw.textlength("TOP", font=tf)
    draw.text((left - 6 + top_w + 26, 88), "3", font=tf, fill=c["accent"])

    draw.rectangle([left, 268, left + 120, 274], fill=c["accent"])

    draw.text((left, 300), CATEGORY, font=font(44, 900), fill=c["text"])
    tracked(draw, (left, 366), WEEK, font(22, 700), c["muted"], 3.0)
    tracked(draw, (left, 408), "NEW TOP 3 EVERY WEEK", font(17, 700), c["muted"], 2.4)

    x = 660
    width = W - x - 64
    y = 96
    for i, (title, artist) in enumerate(TRACKS, start=1):
        draw.text((x, y + 8), f"0{i}", font=font(22, 700), fill=c["soft"])
        title_font = fit(draw, title, width - 60, 46, 28)
        draw.text((x + 56, y), title, font=title_font, fill=c["text"])
        artist_font = font(21, 400)
        body_y = y + title_font.size + 10
        for line in wrap(draw, artist, artist_font, width - 60):
            draw.text((x + 56, body_y), line, font=artist_font, fill=c["body"])
            body_y += 27
        if i < len(TRACKS):
            draw.line([(x, y + 174), (x + width, y + 174)], fill=c["rule"], width=2)
        y += 200

    draw.text((left, H - 66), "@mainstay", font=font(26, 400), fill=c["muted"])

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"accent-{key}.png"
    img.save(path, "PNG")
    print(f"saved {path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    for key, colours in OPTIONS.items():
        draw_card(key, colours)
