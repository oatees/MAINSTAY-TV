"""Generate the weekly YouTube Top 3 thumbnail (1280x720).

Edit WEEK / DISPLAY_WEEK / TRACKS below for each episode, then run:
    python tools/make_top3_thumbnail.py

Output: brand/graphics/yt-top3-<WEEK>.png
"""
from __future__ import annotations
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand" / "graphics"
FONT_DIR = Path(r"C:\Windows\Fonts")

NAVY = (11, 31, 58)
CARD_BORDER = (35, 64, 95)
BLUE = (37, 99, 235)
BLUE_SOFT = (111, 168, 255)
WHITE = (255, 255, 255)
BODY = (201, 214, 229)
MUTED = (143, 168, 196)

WEEK = "2026-W50"
DISPLAY_WEEK = "WEEK 50"
CATEGORY = "SA HIP-HOP"
TRACKS = [
    ("Jollof", "G-TECH 2bit, Priddy Ugly, Giftinperson & Roiii"),
    ("4Sho", "Flow Jones Jr. ft. Yung Tyran"),
    ("GIMBA", "Hurricane Dan Fischer"),
]

W, H = 1280, 720


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


def base() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), NAVY)
    wash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    start = int(W * 0.52)
    for x in range(start, W):
        alpha = int(26 * (x - start) / (W - start))
        wd.line([(x, 0), (x, H)], fill=(37, 99, 235, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), wash).convert("RGB")
    return img, ImageDraw.Draw(img)


def tracked(draw, xy, text, fnt, fill, tracking=3.0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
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


def fit(draw, text, name, max_width, start, minimum):
    size = start
    while size > minimum and draw.textlength(text, font=font(name, size)) > max_width:
        size -= 2
    return font(name, size)


def draw_thumbnail():
    img, draw = base()

    # left accent
    draw.rectangle([0, 0, 10, H], fill=BLUE)

    left = 64
    tracked(draw, (left, 54), "MAINSTAY  ·  WEEKLY TOP 3", font("segoeuib.ttf", 21), BLUE_SOFT, 3.2)

    # TOP 3
    tf = font("ariblk.ttf", 148)
    draw.text((left - 6, 88), "TOP", font=tf, fill=WHITE)
    top_w = draw.textlength("TOP", font=tf)
    draw.text((left - 6 + top_w + 26, 88), "3", font=tf, fill=BLUE)

    # rule
    draw.rectangle([left, 268, left + 120, 274], fill=BLUE)

    # category + week
    draw.text((left, 300), CATEGORY, font=font("ariblk.ttf", 44), fill=WHITE)
    tracked(draw, (left, 362), DISPLAY_WEEK, font("segoeuib.ttf", 22), MUTED, 3.0)
    tracked(draw, (left, 404), "NEW TOP 3 EVERY WEEK", font("segoeuib.ttf", 17), MUTED, 2.4)

    # track list
    x = 660
    width = W - x - 64
    y = 96
    for i, (title, artist) in enumerate(TRACKS, start=1):
        draw.text((x, y + 8), f"0{i}", font=font("segoeuib.ttf", 22), fill=BLUE_SOFT)
        title_font = fit(draw, title, "ariblk.ttf", width - 60, 46, 28)
        draw.text((x + 56, y), title, font=title_font, fill=WHITE)
        artist_font = font("segoeui.ttf", 21)
        body_y = y + title_font.size + 10
        for line in wrap(draw, artist, artist_font, width - 60):
            draw.text((x + 56, body_y), line, font=artist_font, fill=BODY)
            body_y += 27
        if i < len(TRACKS):
            draw.line([(x, y + 174), (x + width, y + 174)], fill=CARD_BORDER, width=2)
        y += 200

    # footer
    draw.text((left, H - 66), "@mainstay", font=font("segoeui.ttf", 26), fill=MUTED)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"yt-top3-{WEEK}.png"
    img.save(path, "PNG")
    print(f"saved {path} ({img.size[0]}x{img.size[1]})")
    return path


if __name__ == "__main__":
    draw_thumbnail()
