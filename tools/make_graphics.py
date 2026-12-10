"""Generate MainStay TV brand graphics for IG, TikTok, WhatsApp.

Renders PNGs (ready to post) into brand/graphics/. Palette from make_banner.py:
navy #0B1F3A, card #102A4C, blue #2563EB, blue-soft #6FA8FF, white, body #C9D6E5, muted #8FA8C4, dim #4A6485.
"""
from __future__ import annotations
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV")
OUT = ROOT / "brand" / "graphics"
FONT_DIR = Path(r"C:\Windows\Fonts")

NAVY = (11, 31, 58)
NAVY_CARD = (16, 42, 76)
CARD_BORDER = (35, 64, 95)
BLUE = (37, 99, 235)
BLUE_SOFT = (111, 168, 255)
WHITE = (255, 255, 255)
BODY = (201, 214, 229)
MUTED = (143, 168, 196)
DIM = (74, 100, 133)

OUT.mkdir(parents=True, exist_ok=True)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


def base(W: int, H: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), NAVY)
    draw = ImageDraw.Draw(img)
    # blue wash on the right for depth
    wash = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    start = int(W * 0.55)
    for x in range(start, W):
        alpha = int(18 * (x - start) / (W - start))
        wd.line([(x, 0), (x, H)], fill=(37, 99, 235, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), wash).convert("RGB")
    draw = ImageDraw.Draw(img)
    return img, draw


def tracked(draw, xy, text, fnt, fill, tracking=2.0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def center_text(draw, cx, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)


def wrap(draw, text, fnt, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if draw.textlength(candidate, font=fnt) <= max_width:
            line = candidate
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def rule(draw, x, y, w, h=6, fill=BLUE):
    draw.rectangle([x, y, x + w, y + h], fill=fill)


def save(img, name):
    path = OUT / name
    img.save(path, "PNG")
    print(f"saved {path} ({img.size[0]}x{img.size[1]})")


def logo_wordmark(W=1200, H=400):
    img, draw = base(W, H)
    # wordmark
    size = 150
    tf = font("ariblk.ttf", size)
    text = "MAINSTAY"
    tw = draw.textlength(text, font=tf)
    x = (W - tw) / 2
    y = H // 2 - size // 2 - 20
    draw.text((x, y), text, font=tf, fill=WHITE)
    # blue rule under
    rule(draw, (W - 260) // 2, y + size + 16, 260)
    # handle
    hf = font("segoeui.ttf", 34)
    center_text(draw, W / 2, y + size + 40, "@mainstay", hf, MUTED)
    save(img, "logo-wordmark.png")
    return img


def monogram(W=1080, H=1080):
    img, draw = base(W, H)
    # rounded square outline
    pad = 120
    draw.rounded_rectangle([pad, pad, W - pad, H - pad], radius=60, outline=CARD_BORDER, width=4, fill=NAVY_CARD)
    # accent bar left
    draw.rectangle([pad, pad + 60, pad + 8, H - pad - 60], fill=BLUE)
    # MS letters
    tf = font("ariblk.ttf", 360)
    text = "MS"
    tw = draw.textlength(text, font=tf)
    # approximate vertical centering
    draw.text(((W - tw) / 2, (H - 360) / 2 - 20), text, font=tf, fill=WHITE)
    # handle below
    hf = font("segoeui.ttf", 40)
    center_text(draw, W / 2, H - pad - 70, "@mainstay", hf, MUTED)
    save(img, "logo-monogram.png")
    return img


def profile_pic(platform, W=1080, H=1080):
    img, draw = base(W, H)
    # circle-safe: monogram centered
    tf = font("ariblk.ttf", 300)
    text = "MS"
    tw = draw.textlength(text, font=tf)
    draw.text(((W - tw) / 2, (H - 300) / 2 - 30), text, font=tf, fill=WHITE)
    # blue rule under letters
    rule(draw, (W - 180) // 2, (H // 2) + 150, 180, h=5)
    hf = font("segoeui.ttf", 36)
    center_text(draw, W / 2, (H // 2) + 175, "MAINSTAY", hf, BLUE_SOFT)
    save(img, f"profile-{platform}.png")
    return img


def feed_post(W=1080, H=1080):
    img, draw = base(W, H)
    left = 96
    # kicker
    kf = font("segoeuib.ttf", 26)
    tracked(draw, (left, 110), "MAINSTAY  ·  CULTURE DROP", kf, BLUE_SOFT, 3.0)
    # title
    tf = font("ariblk.ttf", 96)
    draw.text((left, 170), "NEW", font=tf, fill=WHITE)
    draw.text((left, 270), "DROP", font=tf, fill=BLUE)
    rule(draw, left, 390, 140)
    # subtitle
    sf = font("segoeui.ttf", 34)
    for i, line in enumerate(wrap(draw, "Fresh from the culture desk. Tap in.", sf, W - 2 * left)):
        draw.text((left, 420 + i * 46), line, font=sf, fill=BODY)
    # bottom handle
    hf = font("segoeui.ttf", 28)
    draw.text((left, H - 90), "@mainstay", font=hf, fill=MUTED)
    save(img, "ig-feed-post.png")
    return img


def story_template(platform, W=1080, H=1920):
    img, draw = base(W, H)
    # safe top
    top = 260
    kf = font("segoeuib.ttf", 28)
    tracked(draw, (80, top), "MAINSTAY  ·  " + platform.upper(), kf, BLUE_SOFT, 3.0)
    tf = font("ariblk.ttf", 110)
    draw.text((80, top + 60), "STAY", font=tf, fill=WHITE)
    draw.text((80, top + 180), "TUNED", font=tf, fill=BLUE)
    rule(draw, 80, top + 310, 160)
    sf = font("segoeui.ttf", 40)
    for i, line in enumerate(wrap(draw, "New culture drop — swipe up to watch.", sf, W - 160)):
        draw.text((80, top + 350 + i * 52), line, font=sf, fill=BODY)
    # bottom handle
    hf = font("segoeui.ttf", 32)
    center_text(draw, W / 2, H - 120, "@mainstay", hf, MUTED)
    name = f"{platform}-story.png" if platform != "ig" else "ig-story.png"
    # normalize names
    if platform == "ig":
        name = "ig-story.png"
    elif platform == "tiktok":
        name = "tiktok-cover.png"
    elif platform == "wa":
        name = "wa-status.png"
    save(img, name)
    return img


def broadcast_header(W=1910, H=1000):
    img, draw = base(W, H)
    left = 120
    kf = font("segoeuib.ttf", 30)
    tracked(draw, (left, 140), "MAINSTAY  ·  WHATSAPP CHANNEL", kf, BLUE_SOFT, 3.0)
    tf = font("ariblk.ttf", 150)
    draw.text((left, 220), "STAY", font=tf, fill=WHITE)
    draw.text((left, 380), "CONNECTED", font=tf, fill=BLUE)
    rule(draw, left, 560, 200)
    sf = font("segoeui.ttf", 44)
    for i, line in enumerate(wrap(draw, "Drops, Top 3 and culture — straight to your phone.", sf, W - 2 * left)):
        draw.text((left, 600 + i * 56), line, font=sf, fill=BODY)
    hf = font("segoeui.ttf", 36)
    draw.text((left, H - 100), "@mainstay", font=hf, fill=MUTED)
    save(img, "wa-broadcast-header.png")
    return img


def highlight_cover(label, W=1080, H=1080):
    img, draw = base(W, H)
    # circle-safe monogram-style: large label
    tf = font("ariblk.ttf", 96)
    # wrap label into up to 2 lines
    words = label.split()
    lines = words if len(words) <= 2 else [" ".join(words[:len(words)//2]), " ".join(words[len(words)//2:])]
    y = (H // 2) - (len(lines) * 110) // 2
    for line in lines:
        tw = draw.textlength(line, font=tf)
        draw.text(((W - tw) / 2, y), line, font=tf, fill=WHITE)
        y += 110
    rule(draw, (W - 120) // 2, y + 10, 120, h=5)
    hf = font("segoeui.ttf", 34)
    center_text(draw, W / 2, y + 30, "MAINSTAY", hf, BLUE_SOFT)
    slug = label.lower().replace(" ", "-")
    save(img, f"highlight-{slug}.png")
    return img


def main():
    logo_wordmark()
    monogram()
    for p in ("ig", "tiktok", "whatsapp"):
        profile_pic(p)
    feed_post()
    story_template("ig")
    story_template("tiktok")
    story_template("wa")
    broadcast_header()
    for lbl in ("Top 3", "Artists", "Drops", "Culture"):
        highlight_cover(lbl)
    print("done")


if __name__ == "__main__":
    main()
