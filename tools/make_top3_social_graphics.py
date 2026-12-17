"""Generate the weekly Top 3 social graphics.

Text-only cards in the blue-on-ink identity: ink #0B1220, accent blue #3B8CFF.
No source imagery is used.
Edit WEEK / DISPLAY_WEEK / CATEGORY / TRACKS for each episode, then run:
    python3 tools/make_top3_social_graphics.py

Outputs in brand/graphics/:
    yt-top3-<WEEK>.png        1280x720  YouTube thumbnail
    ig-top3-<WEEK>.png        1080x1350 Instagram feed
    tiktok-top3-<WEEK>.png    1080x1920 TikTok cover / Story
    whatsapp-top3-<WEEK>.png  1080x1080 WhatsApp
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand" / "graphics"
FONT_PATH = Path(os.environ.get("MAINSTAY_FONT", "/tmp/fonts/Archivo.ttf"))

WEEK = "2026-W51"
DISPLAY_WEEK = "WEEK 51"
<<<<<<< Updated upstream
CATEGORY = "SA HIP-HOP"
TRACKS = [
    ("Crash Out Like Ye", "Gino Luka"),
    ("Time O’clock", "MACK."),
    ("Deep In My Heart", "ZIS & The Curator"),
=======
TRACKS = [
    ("01", "Deep In My Heart", "ZIS & The Curator", "cxVWKLM7QjA"),
    ("02", "Time O’clock", "MACK.", "31NhhaS12DU"),
    ("03", "Crash Out Like Ye", "Gino Luka", "bSFHXYu2Rnk"),
>>>>>>> Stashed changes
]

HANDLE_YT = "@mainstaytv"
HANDLE_IG = "@mainstaytv"
HANDLE_TIKTOK = "@mainstaytv267"
HANDLE_WA = "@mainstaytv"

INK = (11, 18, 32)
BLUE = (59, 140, 255)
BLUE_SOFT = (156, 196, 255)
TEXT = (246, 248, 252)
BODY = (199, 211, 230)
MUTED = (131, 149, 176)
RULE = (34, 49, 74)


def font(size: int, weight: int = 900, width: int = 100) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT_PATH), size)
    try:
        f.set_variation_by_axes([weight, width])
    except Exception:
        pass
    return f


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


def sticker_width(text: str, size: int = 22) -> int:
    fnt = font(size, 800)
    return int(tracked_width(text, fnt, 2.2) + 44)


def sticker(img: Image.Image, x: int, y: int, text: str, size: int = 22, angle: float = -4.0):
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
    return w, h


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


def footer(draw, x: int, y: int, handle: str, size: int = 24):
    fnt = font(size, 500)
    draw.text((x + 24, y), handle, font=fnt, fill=MUTED)
    bbox = draw.textbbox((x + 24, y), handle, font=fnt)
    mid = (bbox[1] + bbox[3]) // 2
    sq = max(8, size // 3)
    draw.rectangle([x, mid - sq // 2, x + sq, mid + sq // 2], fill=BLUE)


def track_rows(draw, left: int, right: int, top: int, row_h: int, title_size: int,
               artist_size: int, artist_gap: int, rule_gap: int, num_size: int):
    width = right - left
    title_max = width - num_size - 34
    for i, (title, artist) in enumerate(TRACKS, start=1):
        y = top + (i - 1) * row_h
        draw.text((left, y + max(4, (title_size - num_size) // 3)), f"0{i}",
                  font=font(num_size, 800), fill=BLUE_SOFT)
        tfont = fit(draw, title, title_max, title_size, max(24, title_size - 20))
        tx = left + num_size + 28
        draw.text((tx, y), title, font=tfont, fill=TEXT)
        afont = font(artist_size, 400)
        ay = y + artist_gap
        for line in wrap(draw, artist, afont, width - num_size - 28):
            draw.text((tx, ay), line, font=afont, fill=BODY)
            ay += int(artist_size * 1.28)
        if i < len(TRACKS):
            ry = y + rule_gap
            draw.line([(left, ry), (right, ry)], fill=RULE, width=2)


def make_youtube():
    w, h = 1280, 720
    img = background(w, h)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 11, h], fill=BLUE)
    left, right = 64, w - 64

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

    footer(draw, left, h - 76, HANDLE_YT, size=26)

    path = OUT / f"yt-top3-{WEEK}.png"
    img.save(path, "PNG", optimize=True)
    return path


def make_instagram():
    w, h = 1080, 1350
    img = background(w, h)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 13, h], fill=BLUE)
    left, right = 72, w - 72

<<<<<<< Updated upstream
    lockup(draw, left, 70, 22, 14)
    sticker(img, right - sticker_width(DISPLAY_WEEK, 22), 58, DISPLAY_WEEK, size=22)
    draw = ImageDraw.Draw(img)
=======
    hero = Image.open(ROOT / "research" / "thumbnails" / "bSFHXYu2Rnk.jpg").convert("RGB")
    hero = cover(hero, (1080, 760))
    hero = hero.filter(ImageFilter.GaussianBlur(0.2)).convert("RGBA")
    hero = Image.alpha_composite(hero, Image.new("RGBA", (1080, 760), (11, 31, 58, 72)))
    img.paste(hero.convert("RGB"), (0, 0))
>>>>>>> Stashed changes

    hero_size = 300
    hero_y = 138
    tf = font(hero_size, 900)
    draw.text((left - 8, hero_y), "TOP", font=tf, fill=TEXT)
    top_w = draw.textlength("TOP", font=tf)
    hero_bbox = draw.textbbox((left - 8, hero_y), "TOP", font=tf)
    draw.text((left - 8 + top_w + 34, hero_y), "3", font=tf, fill=BLUE)

<<<<<<< Updated upstream
    rule_y = hero_bbox[3] + 38
    draw.rectangle([left, rule_y, left + 148, rule_y + 8], fill=BLUE)

    cat_font = font(64, 900)
    cat_y = rule_y + 32
    draw.text((left, cat_y), CATEGORY, font=cat_font, fill=TEXT)
    cat_bbox = draw.textbbox((left, cat_y), CATEGORY, font=cat_font)
=======
    d.text((64, 154), "01", font=f("ariblk.ttf", 210), fill=BLUE)
    title = f("ariblk.ttf", 124)
    d.text((64, 430), "CRASH OUT", font=title, fill=WHITE)
    d.text((64, 548), "LIKE YE", font=title, fill=WHITE)

    d.rectangle((64, 790, 1016, 792), fill=(203, 213, 225, 110))
    d.text((64, 835), "THIS WEEK'S", font=f("segoeuib.ttf", 28), fill=SLATE)
    d.text((64, 872), "TOP 3 · WEEK 51", font=f("ariblk.ttf", 82), fill=WHITE)
>>>>>>> Stashed changes

    sub_y = cat_bbox[3] + 28
    tracked(draw, (left, sub_y), "NEW TOP 3 EVERY WEEK", font(20, 700), MUTED, 3.0)
    sub_bottom = sub_y + 22

<<<<<<< Updated upstream
    track_rows(draw, left, right, top=sub_bottom + 76, row_h=212, title_size=60,
               artist_size=28, artist_gap=74, rule_gap=172, num_size=27)

    footer(draw, left, h - 84, HANDLE_IG, size=26)

    path = OUT / f"ig-top3-{WEEK}.png"
    img.save(path, "PNG", optimize=True)
    return path
=======
    d.rectangle((64, 1268, 210, 1274), fill=BLUE)
    d.text((64, 1288), "@mainstay", font=f("segoeui.ttf", 22), fill=MUTED)
    img.save(OUT / f"ig-top3-{WEEK}.png", optimize=True)
>>>>>>> Stashed changes


def make_tiktok():
    w, h = 1080, 1920
    img = background(w, h)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 15, h], fill=BLUE)
    left, right = 72, w - 72

<<<<<<< Updated upstream
    lockup(draw, left, 138, 24, 15)
    sticker(img, right - sticker_width(DISPLAY_WEEK, 24), 126, DISPLAY_WEEK, size=24)
    draw = ImageDraw.Draw(img)
=======
    # Real video thumbnail strip; no stock imagery.
    source = [
        (ROOT / "research" / "thumbnails" / "cxVWKLM7QjA.jpg", "DEEP IN MY HEART", "03"),
        (ROOT / "research" / "thumbnails" / "31NhhaS12DU.jpg", "TIME O’CLOCK", "02"),
        (ROOT / "research" / "thumbnails" / "bSFHXYu2Rnk.jpg", "CRASH OUT LIKE YE", "01"),
    ]
    strip_h = 830
    for i, (path, title_text, num) in enumerate(source):
        box_y = i * 770
        photo = cover(Image.open(path).convert("RGB"), (1080, 770))
        img.paste(photo, (0, box_y))
>>>>>>> Stashed changes

    hero_size = 310
    hero_y = 236
    tf = font(hero_size, 900)
    draw.text((left - 8, hero_y), "TOP", font=tf, fill=TEXT)
    top_w = draw.textlength("TOP", font=tf)
    hero_bbox = draw.textbbox((left - 8, hero_y), "TOP", font=tf)
    draw.text((left - 8 + top_w + 36, hero_y), "3", font=tf, fill=BLUE)

<<<<<<< Updated upstream
    rule_y = hero_bbox[3] + 42
    draw.rectangle([left, rule_y, left + 164, rule_y + 9], fill=BLUE)
=======
    d.rectangle((0, 0, w, 260), fill=(11, 31, 58, 238))
    d.rectangle((64, 84, 118, 92), fill=BLUE)
    logo(d, 64, 112, 1.0)
    d.text((64, 270), DISPLAY_WEEK, font=f("segoeuib.ttf", 32), fill=SLATE)
    d.text((64, 318), "TOP 3", font=f("ariblk.ttf", 130), fill=WHITE)
>>>>>>> Stashed changes

    cat_font = font(72, 900)
    cat_y = rule_y + 34
    draw.text((left, cat_y), CATEGORY, font=cat_font, fill=TEXT)
    cat_bbox = draw.textbbox((left, cat_y), CATEGORY, font=cat_font)

<<<<<<< Updated upstream
    sub_y = cat_bbox[3] + 28
    tracked(draw, (left, sub_y), "NEW TOP 3 EVERY WEEK", font(22, 700), MUTED, 3.4)
    sub_bottom = sub_y + 24

    track_rows(draw, left, right, top=sub_bottom + 86, row_h=238, title_size=68,
               artist_size=32, artist_gap=86, rule_gap=196, num_size=30)

    footer(draw, left, 1536, HANDLE_TIKTOK, size=28)

    path = OUT / f"tiktok-top3-{WEEK}.png"
    img.save(path, "PNG", optimize=True)
    return path
=======
    d.rectangle((64, 1794, 210, 1800), fill=BLUE)
    d.text((64, 1820), "@mainstaytv267", font=f("segoeui.ttf", 24), fill=MUTED)
    img.save(OUT / f"tiktok-top3-{WEEK}.png", optimize=True)
>>>>>>> Stashed changes


def make_whatsapp():
    w, h = 1080, 1080
    img = background(w, h)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 13, h], fill=BLUE)
    left, right = 64, w - 64

<<<<<<< Updated upstream
    lockup(draw, left, 50, 19, 12)
    sticker(img, right - sticker_width(DISPLAY_WEEK, 20), 40, DISPLAY_WEEK, size=20)
    draw = ImageDraw.Draw(img)

    hero_size = 218
    hero_y = 102
    tf = font(hero_size, 900)
    draw.text((left - 6, hero_y), "TOP", font=tf, fill=TEXT)
    top_w = draw.textlength("TOP", font=tf)
    hero_bbox = draw.textbbox((left - 6, hero_y), "TOP", font=tf)
    draw.text((left - 6 + top_w + 24, hero_y), "3", font=tf, fill=BLUE)
=======
    photo = cover(Image.open(ROOT / "research" / "thumbnails" / "bSFHXYu2Rnk.jpg").convert("RGB"), (1080, 650))
    img.paste(photo, (0, 0))

    d = ImageDraw.Draw(img)
    d.rectangle((64, 84, 118, 92), fill=BLUE)
    logo(d, 64, 112, 1.0)
    d.text((64, 180), DISPLAY_WEEK, font=f("segoeuib.ttf", 34), fill=SLATE)
>>>>>>> Stashed changes

    rule_y = hero_bbox[3] + 30
    draw.rectangle([left, rule_y, left + 124, rule_y + 7], fill=BLUE)

    cat_font = font(52, 900)
    cat_y = rule_y + 26
    draw.text((left, cat_y), CATEGORY, font=cat_font, fill=TEXT)
    cat_bbox = draw.textbbox((left, cat_y), CATEGORY, font=cat_font)

<<<<<<< Updated upstream
    sub_y = cat_bbox[3] + 22
    tracked(draw, (left, sub_y), "NEW TOP 3 EVERY WEEK", font(17, 700), MUTED, 2.6)
    sub_bottom = sub_y + 20

    track_rows(draw, left, right, top=sub_bottom + 52, row_h=178, title_size=50,
               artist_size=24, artist_gap=62, rule_gap=146, num_size=23)

    footer(draw, left, h - 64, HANDLE_WA, size=23)

    path = OUT / f"whatsapp-top3-{WEEK}.png"
    img.save(path, "PNG", optimize=True)
    return path


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for make in (make_youtube, make_instagram, make_tiktok, make_whatsapp):
        p = make()
        print(f"saved {p.relative_to(ROOT)} ({Image.open(p).size[0]}x{Image.open(p).size[1]})")
=======
    d.rectangle((64, 1032, 210, 1038), fill=BLUE)
    d.text((64, 1050), "@mainstay", font=f("segoeui.ttf", 20), fill=MUTED)
    img.save(OUT / f"whatsapp-top3-{WEEK}.png", optimize=True)


make_instagram()
make_tiktok()
make_whatsapp()
print("saved:")
print(OUT / f"ig-top3-{WEEK}.png")
print(OUT / f"tiktok-top3-{WEEK}.png")
print(OUT / f"whatsapp-top3-{WEEK}.png")
>>>>>>> Stashed changes
