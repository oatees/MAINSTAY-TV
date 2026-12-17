"""Generate typographic Top 3 social graphics for Instagram, TikTok and WhatsApp.

Edit WEEK / DISPLAY_WEEK / TOPIC / TRACKS below for each episode, then run:
    python tools/make_top3_social_graphics.py

Outputs: brand/graphics/{ig,tiktok,whatsapp}-top3-<WEEK>.png
No source-video stills are used; these cards stay in-house and clearance-safe.
"""
from __future__ import annotations
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand" / "graphics"
FONT_DIR = Path(os.environ.get("MAINSTAY_FONT_DIR", ROOT / "design/spotlights/ara-africa/assets/fonts"))
FONT_ALIASES = {
    "ariblk.ttf": "Archivo-900.ttf",
    "segoeuib.ttf": "Archivo-700.ttf",
    "segoeui.ttf": "Archivo-400.ttf",
}

NAVY = (11, 31, 58)
CARD = (16, 42, 76)
BLUE = (37, 99, 235)
BLUE_SOFT = (111, 168, 255)
WHITE = (255, 255, 255)
SLATE = (203, 213, 225)
MUTED = (143, 168, 196)
RULE = (35, 64, 95)

WEEK = "2026-W51"
DISPLAY_WEEK = "WEEK 51"
CATEGORY = "SA HIP-HOP"
TOPIC = "3 VISUAL RULES"
TRACKS = [
    ("01", "Crash Out Like Ye", "Gino Luka"),
    ("02", "Time O’clock", "MACK."),
    ("03", "Deep In My Heart", "ZIS & The Curator"),
]


def f(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = FONT_DIR / name
    if not path.exists():
        path = FONT_DIR / FONT_ALIASES.get(name, name)
    return ImageFont.truetype(str(path), size)


def tracked(draw, xy, text, fnt, fill, tracking=3.0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def fit(draw, text, name, max_width, start, minimum):
    size = start
    while size > minimum and draw.textlength(text, font=f(name, size)) > max_width:
        size -= 2
    return f(name, size)


def logo(draw, x, y, scale=1.0):
    wordmark = f("segoeuib.ttf", int(20 * scale))
    tracked(draw, (x, y), "MAINSTAY", wordmark, WHITE, 2.2 * scale)
    tx = draw.textlength("MAINSTAY", font=wordmark) + 6.5 * (len("MAINSTAY") - 1) * scale
    draw.rectangle(
        (x + tx + int(14 * scale), y + int(8 * scale),
         x + tx + int(62 * scale), y + int(12 * scale)),
        fill=BLUE,
    )


def topic_tag(draw, x, y, size=22):
    tag_font = f("segoeuib.ttf", size)
    width = int(sum(draw.textlength(ch, font=tag_font) + 2.4 for ch in TOPIC) + 38)
    draw.rectangle((x, y, x + width, y + int(size * 2.15)), fill=BLUE)
    tracked(draw, (x + 18, y + int(size * 0.52)), TOPIC, tag_font, WHITE, 2.4)
    return width


def make_instagram():
    w, h = 1080, 1350
    img = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 16), fill=BLUE)
    tracked(d, (64, 78), "MAINSTAY  ·  WEEKLY TOP 3", f("segoeuib.ttf", 24), BLUE_SOFT, 3.2)

    top_font = f("ariblk.ttf", 170)
    d.text((58, 132), "TOP", font=top_font, fill=WHITE)
    d.text((58 + d.textlength("TOP", font=top_font) + 24, 132), "3", font=top_font, fill=BLUE)
    d.rectangle((64, 334, 214, 342), fill=BLUE)

    d.text((64, 380), CATEGORY, font=f("ariblk.ttf", 46), fill=WHITE)
    tracked(d, (64, 444), DISPLAY_WEEK, f("segoeuib.ttf", 24), MUTED, 3.2)
    topic_tag(d, 64, 496, 24)

    y = 650
    d.line((64, y - 30, w - 64, y - 30), fill=RULE, width=3)
    for num, title, artist in TRACKS:
        d.text((64, y + 6), num, font=f("segoeuib.ttf", 28), fill=BLUE_SOFT)
        title_font = fit(d, title, "ariblk.ttf", w - 260, 64, 38)
        d.text((160, y - 8), title, font=title_font, fill=WHITE)
        d.text((160, y + title_font.size + 4), artist, font=f("segoeui.ttf", 26), fill=SLATE)
        y += 180
        d.line((64, y - 24, w - 64, y - 24), fill=RULE, width=2)

    tracked(d, (64, 1260), "NEW TOP 3 EVERY WEEK", f("segoeuib.ttf", 18), MUTED, 2.6)
    d.text((w - 230, 1256), "@mainstay", font=f("segoeui.ttf", 24), fill=MUTED)
    img.save(OUT / f"ig-top3-{WEEK}.png", optimize=True)


def make_tiktok():
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 16), fill=BLUE)
    tracked(d, (72, 104), "MAINSTAY  ·  WEEKLY TOP 3", f("segoeuib.ttf", 28), BLUE_SOFT, 3.6)

    top_font = f("ariblk.ttf", 230)
    d.text((66, 190), "TOP", font=top_font, fill=WHITE)
    d.text((66 + d.textlength("TOP", font=top_font) + 34, 190), "3", font=top_font, fill=BLUE)
    d.rectangle((72, 490, 252, 500), fill=BLUE)
    d.text((72, 548), CATEGORY, font=f("ariblk.ttf", 58), fill=WHITE)
    tracked(d, (72, 628), DISPLAY_WEEK, f("segoeuib.ttf", 30), MUTED, 4.0)
    topic_tag(d, 72, 700, 28)

    y = 940
    for num, title, artist in TRACKS:
        d.rectangle((72, y, w - 72, y + 218), fill=CARD, outline=RULE, width=2)
        d.rectangle((72, y, 80, y + 218), fill=BLUE)
        d.text((112, y + 34), num, font=f("segoeuib.ttf", 34), fill=BLUE_SOFT)
        title_font = fit(d, title, "ariblk.ttf", w - 340, 68, 40)
        d.text((224, y + 28), title, font=title_font, fill=WHITE)
        d.text((224, y + 122), artist, font=f("segoeui.ttf", 32), fill=SLATE)
        y += 258

    d.rectangle((72, 1784, 252, 1790), fill=BLUE)
    tracked(d, (72, 1810), "NEW TOP 3 EVERY WEEK", f("segoeuib.ttf", 22), MUTED, 3.0)
    d.text((w - 300, 1806), "@mainstaytv267", font=f("segoeui.ttf", 26), fill=MUTED)
    img.save(OUT / f"tiktok-top3-{WEEK}.png", optimize=True)


def make_whatsapp():
    w, h = 1080, 1080
    img = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 16), fill=BLUE)
    tracked(d, (64, 68), "MAINSTAY  ·  WEEKLY TOP 3", f("segoeuib.ttf", 22), BLUE_SOFT, 3.0)

    top_font = f("ariblk.ttf", 148)
    d.text((58, 120), "TOP", font=top_font, fill=WHITE)
    d.text((58 + d.textlength("TOP", font=top_font) + 22, 120), "3", font=top_font, fill=BLUE)
    d.text((64, 292), CATEGORY, font=f("ariblk.ttf", 40), fill=WHITE)
    tracked(d, (64, 348), DISPLAY_WEEK, f("segoeuib.ttf", 22), MUTED, 3.0)
    topic_tag(d, 64, 398, 20)

    y = 540
    for num, title, artist in TRACKS:
        d.text((64, y + 6), num, font=f("segoeuib.ttf", 24), fill=BLUE_SOFT)
        title_font = fit(d, title, "ariblk.ttf", w - 250, 50, 32)
        d.text((142, y - 6), title, font=title_font, fill=WHITE)
        d.text((142, y + title_font.size + 2), artist, font=f("segoeui.ttf", 24), fill=SLATE)
        y += 142
        d.line((64, y - 24, w - 64, y - 24), fill=RULE, width=2)

    d.rectangle((64, 1000, 210, 1006), fill=BLUE)
    tracked(d, (64, 1020), "NEW TOP 3 EVERY WEEK", f("segoeuib.ttf", 16), MUTED, 2.2)
    d.text((w - 220, 1018), "@mainstay", font=f("segoeui.ttf", 22), fill=MUTED)
    img.save(OUT / f"whatsapp-top3-{WEEK}.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    make_instagram()
    make_tiktok()
    make_whatsapp()
    print(f"saved {OUT / f'ig-top3-{WEEK}.png'}")
    print(f"saved {OUT / f'tiktok-top3-{WEEK}.png'}")
    print(f"saved {OUT / f'whatsapp-top3-{WEEK}.png'}")
