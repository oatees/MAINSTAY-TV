"""Generate MainStay TV YouTube channel art.

Renders into brand/graphics/:
  yt-banner.png     2560x1440  (safe area 1546x423 centered; 6 MB cap)
  yt-avatar.png      800x800   (square, shown as a 98 px circle)
  yt-watermark.png   150x150   (transparent, under 1 MB)

Palette matches make_graphics.py: navy #0B1F3A, blue #2563EB.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV")
OUT = ROOT / "brand" / "graphics"
FONT_DIR = Path(r"C:\Windows\Fonts")

NAVY = (11, 31, 58)
NAVY_CARD = (16, 42, 76)
BLUE = (37, 99, 235)
BLUE_SOFT = (111, 168, 255)
WHITE = (255, 255, 255)
BODY = (201, 214, 229)
MUTED = (143, 168, 196)

OUT.mkdir(parents=True, exist_ok=True)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


def base(W: int, H: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), NAVY)
    wash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    start = int(W * 0.55)
    for x in range(start, W):
        alpha = int(22 * (x - start) / (W - start))
        wd.line([(x, 0), (x, H)], fill=(37, 99, 235, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), wash).convert("RGB")
    return img, ImageDraw.Draw(img)


def tracked(draw, xy, text, fnt, fill, tracking=2.0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


def tracked_width(draw, text, fnt, tracking=2.0):
    return sum(draw.textlength(ch, font=fnt) for ch in text) + tracking * (len(text) - 1)


def center(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def center_tracked(draw, cx, y, text, fnt, fill, tracking=2.0):
    w = tracked_width(draw, text, fnt, tracking)
    tracked(draw, (cx - w / 2, y), text, fnt, fill, tracking)


def save(img, name):
    path = OUT / name
    img.save(path, "PNG", optimize=True)
    print(f"saved {path} ({img.size[0]}x{img.size[1]}, {path.stat().st_size // 1024} KB)")


def banner(W=2560, H=1440):
    """Safe area is 1546x423 centered; everything must sit inside it."""
    img, draw = base(W, H)
    cx = W / 2
    safe_top, safe_h = (H - 423) // 2, 423
    cursor = safe_top + 4

    kf = font("segoeuib.ttf", 34)
    center_tracked(draw, cx, cursor, "MAINSTAY  ·  SOUTH AFRICA", kf, BLUE_SOFT, 5.0)
    cursor += 60

    # Headline, measured so the rule can match its width.
    tf = font("ariblk.ttf", 168)
    tw = draw.textlength("MAINSTAY", font=tf)
    draw.text((cx - tw / 2, cursor), "MAINSTAY", font=tf, fill=WHITE)
    box = draw.textbbox((cx - tw / 2, cursor), "MAINSTAY", font=tf)
    cursor = box[3] + 30

    draw.rectangle([cx - tw / 2, cursor, cx + tw / 2, cursor + 7], fill=BLUE)
    cursor += 40

    sf = font("segoeui.ttf", 40)
    center(draw, cx, cursor, "Culture, curated. Top 3 every week.", sf, BODY)
    cursor += 57

    hf = font("segoeui.ttf", 30)
    center(draw, cx, cursor, "@mainstay", hf, MUTED)

    assert cursor + 38 <= safe_top + safe_h, "banner content exceeds the 1546x423 safe area"
    save(img, "yt-banner.png")


def avatar(W=800, H=800):
    """Reads at 98 px, so keep it to a monogram."""
    img, draw = base(W, H)
    tf = font("ariblk.ttf", 330)
    text = "MS"
    tw = draw.textlength(text, font=tf)
    draw.text(((W - tw) / 2, (H - 330) / 2 - 26), text, font=tf, fill=WHITE)
    save(img, "yt-avatar.png")


def watermark(S=150):
    """Transparent; YouTube renders it over video, so no background plate."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    tf = font("ariblk.ttf", 64)
    tw = draw.textlength("MS", font=tf)
    draw.text(((S - tw) / 2, 34), "MS", font=tf, fill=(255, 255, 255, 235))
    draw.rectangle([(S - 46) / 2, 110, (S + 46) / 2, 115], fill=(37, 99, 235, 245))
    save(img, "yt-watermark.png")


def main():
    banner()
    avatar()
    watermark()
    print("done")


if __name__ == "__main__":
    main()
