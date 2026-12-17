"""Generate MainStay TV social graphics in the blue-on-ink identity.

Renders PNGs (ready to post) into brand/graphics/:
  logo-wordmark.png        1200x400   horizontal logo
  logo-monogram.png        1080x1080  app icon / avatar base
  profile-*.png            1080x1080  IG, TikTok, WhatsApp profile pictures
  ig-feed-post.png         1080x1080  Instagram feed template
  ig-story.png             1080x1920  Instagram Story / Reel cover
  tiktok-cover.png         1080x1920  TikTok cover
  wa-status.png            1080x1920  WhatsApp Status
  wa-broadcast-header.png  1910x1000  WhatsApp Channel header
  highlight-*.png          1080x1080  Instagram Highlight covers
  yt-watermark.png         150x150    YouTube video watermark (transparent)

Palette: ink #0B1220, accent blue #3B8CFF, soft blue #9CC4FF, Archivo.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

try:
    from make_youtube_art import (
        BLUE,
        BODY,
        INK,
        MUTED,
        SOFT,
        TEXT,
        avatar_image,
        background,
        center_tracked,
        draw_paired_word,
        font,
        tracked,
        tracked_width,
    )
except ImportError:
    from .make_youtube_art import (
        BLUE,
        BODY,
        INK,
        MUTED,
        SOFT,
        TEXT,
        avatar_image,
        background,
        center_tracked,
        draw_paired_word,
        font,
        tracked,
        tracked_width,
    )

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand" / "graphics"
RULE = (34, 49, 74)

HANDLE_MAIN = "@mainstaytv"
HANDLE_TIKTOK = "@mainstaytv267"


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


def fit(draw, text, max_width, start, minimum, weight=900):
    size = start
    while size > minimum and draw.textlength(text, font=font(size, weight)) > max_width:
        size -= 2
    return font(size, weight)


def fit_stack_size(draw, words, max_width, start, minimum, weight=900):
    size = start
    while size > minimum:
        fnt = font(size, weight)
        if max(draw.textlength(word, font=fnt) for word in words) <= max_width:
            return size
        size -= 2
    return minimum


def rule(draw, x, y, w, h=8, fill=BLUE):
    draw.rectangle([x, y, x + w, y + h], fill=fill)


def save(img, name):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    img.save(path, "PNG", optimize=True)
    print(f"saved {path.relative_to(ROOT)} ({img.size[0]}x{img.size[1]}, {path.stat().st_size // 1024} KB)")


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


def lockup(draw, x: int, y: int, size: int = 22, square: int = 13, text: str = "MAINSTAY TV"):
    sq_y = y + int(size * 0.32)
    draw.rectangle([x, sq_y, x + square, sq_y + square], fill=BLUE)
    tracked(draw, (x + square + 14, y), text, font(size, 700), SOFT, size * 0.16)


def footer(draw, x: int, y: int, handle: str, size: int = 26):
    fnt = font(size, 500)
    draw.text((x + 24, y), handle, font=fnt, fill=MUTED)
    bbox = draw.textbbox((x + 24, y), handle, font=fnt)
    mid = (bbox[1] + bbox[3]) // 2
    sq = max(8, size // 3)
    draw.rectangle([x, mid - sq // 2, x + sq, mid + sq // 2], fill=BLUE)


def center_footer(draw, cx: int, y: int, handle: str, size: int = 26):
    fnt = font(size, 500)
    tw = draw.textlength(handle, font=fnt)
    sq = max(8, size // 3)
    gap = 14
    total = sq + gap + tw
    x = cx - total / 2
    draw.text((x + sq + gap, y), handle, font=fnt, fill=MUTED)
    bbox = draw.textbbox((x + sq + gap, y), handle, font=fnt)
    mid = (bbox[1] + bbox[3]) // 2
    draw.rectangle([x, mid - sq // 2, x + sq, mid + sq // 2], fill=BLUE)


def draw_headline_stack(draw, left: int, top: int, a: str, b: str, size: int, gap_ratio: float = 0.045):
    """Draw two big words stacked tight; white A, blue B. Returns visual bottom."""
    tf = font(size, 900)
    x = left - round(size * 0.03)
    draw.text((x, top), a, font=tf, fill=TEXT)
    bb_a = draw.textbbox((x, top), a, font=tf)
    off_b = draw.textbbox((0, 0), b, font=tf)
    y_b = bb_a[3] + round(size * gap_ratio) - off_b[1]
    draw.text((x, y_b), b, font=tf, fill=BLUE)
    bb_b = draw.textbbox((x, y_b), b, font=tf)
    return bb_b[3]


def draw_ticker(draw, W: int, y: int, h: int = 90, size: int = 44):
    """Blue ticker strip with the brand line fitted edge to edge."""
    draw.rectangle([0, y, W, y + h], fill=BLUE)
    text = "NEW TOP 3 EVERY WEEK  ·  HERE TO STAY"
    tracking = 2.2
    while size > 28 and tracked_width(text, font(size, 900), tracking) > W - 56:
        size -= 1
    fnt = font(size, 900)
    tw = tracked_width(text, fnt, tracking)
    bbox = draw.textbbox((0, 0), text, font=fnt)
    ty = y + (h - (bbox[3] - bbox[1])) / 2 - bbox[1]
    tracked(draw, ((W - tw) / 2, ty), text, fnt, INK, tracking)


def ghost_word(img: Image.Image, word: str, x_right: int, y: int, size: int):
    draw = ImageDraw.Draw(img)
    fnt = font(size, 900, 105)
    draw.text((x_right - draw.textlength(word, font=fnt), y), word, font=fnt, fill=RULE)
    return ImageDraw.Draw(img)


def logo_wordmark(W=1200, H=400):
    img = background(W, H, start_frac=0.42)
    draw = ImageDraw.Draw(img)
    cx = W // 2

    bottom, _ = draw_paired_word(draw, cx, 94, "MAINSTAY", "TV",
                                 max_width=1000, start=150, gap=18)
    rule_y = bottom + 28
    rule(draw, cx - 120, rule_y, 240, h=8)
    center_footer(draw, cx, rule_y + 38, HANDLE_MAIN, size=30)
    save(img, "logo-wordmark.png")


def monogram(W=1080, H=1080):
    img = avatar_image(W, H)
    save(img, "logo-monogram.png")


def profile_pic(platform, W=1080, H=1080):
    img = avatar_image(W, H)
    save(img, f"profile-{platform}.png")


def feed_post(W=1080, H=1080):
    img = background(W, H, start_frac=0.24)
    sw = sticker_width("CULTURE DROP", 22)
    sticker(img, W - 72 - sw, 62, "CULTURE DROP", size=22)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 14, H], fill=BLUE)
    lockup(draw, 72, 70, 22, 14)

    gf = font(330, 900, 105)
    gx = W - 54 - draw.textlength("TV", font=gf)
    draw.text((gx, 728), "TV", font=gf, fill=RULE)

    left = 72
    size = fit_stack_size(draw, ["NEW", "DROP"], W - 144, 252, 150)
    bottom = draw_headline_stack(draw, left, 168, "NEW", "DROP", size)

    rule_y = bottom + 36
    rule(draw, left, rule_y, 172, h=9)

    sf = font(38, 500)
    sy = rule_y + 38
    for line in wrap(draw, "Fresh from the culture desk. Tap in.", sf, 760):
        draw.text((left, sy), line, font=sf, fill=BODY)
        sy += 50

    footer(draw, left, H - 96, HANDLE_MAIN, size=27)
    save(img, "ig-feed-post.png")


def story_template(platform, W=1080, H=1920):
    if platform == "ig":
        name = "ig-story.png"
        handle = HANDLE_MAIN
        sticker_text = "NEW DROP"
        head_a, head_b = "STAY", "TUNED"
        body = "New culture drop — tap to watch."
    elif platform == "tiktok":
        name = "tiktok-cover.png"
        handle = HANDLE_TIKTOK
        sticker_text = "WATCH NOW"
        head_a, head_b = "STAY", "TUNED"
        body = "New culture drop — tap to watch."
    else:
        name = "wa-status.png"
        handle = HANDLE_MAIN
        sticker_text = "CULTURE DROP"
        head_a, head_b = "NEW", "DROP"
        body = "Fresh from the culture desk. Tap in."

    img = background(W, H, start_frac=0.24)
    sw = sticker_width(sticker_text, 24)
    sticker(img, W - 76 - sw, 206, sticker_text, size=24)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 16, H], fill=BLUE)
    lockup(draw, 76, 222, 26, 16)

    # Large ghost mark in the lower half.
    gf = font(430, 900, 105)
    gx = W - 58 - draw.textlength("TV", font=gf)
    draw.text((gx, 1010), "TV", font=gf, fill=RULE)

    left = 76
    size = fit_stack_size(draw, [head_a, head_b], W - 152, 320, 180)
    bottom = draw_headline_stack(draw, left, 342, head_a, head_b, size)

    rule_y = bottom + 40
    rule(draw, left, rule_y, 184, h=10)

    sf = font(42, 500)
    sy = rule_y + 38
    for line in wrap(draw, body, sf, 800):
        draw.text((left, sy), line, font=sf, fill=BODY)
        sy += 54

    tracked(draw, (left, 1318), "CULTURE, CURATED.", font(22, 700), MUTED, 3.4)
    draw_ticker(draw, W, 1432, h=92, size=44)
    footer(draw, left, 1572, handle, size=28)
    save(img, name)


def broadcast_header(W=1910, H=1000):
    img = background(W, H, start_frac=0.4)
    sw = sticker_width("HERE TO STAY", 28)
    sticker(img, W - 104 - sw, 92, "HERE TO STAY", size=28)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 18, H], fill=BLUE)
    lockup(draw, 104, 98, 28, 18, text="MAINSTAY TV  ·  WHATSAPP CHANNEL")

    gf = font(330, 900, 105)
    gx = W - 100 - draw.textlength("TV", font=gf)
    draw.text((gx, 642), "TV", font=gf, fill=RULE)

    left = 104
    size = fit_stack_size(draw, ["STAY", "CONNECTED"], W - 208, 176, 110)
    bottom = draw_headline_stack(draw, left, 184, "STAY", "CONNECTED", size)

    rule_y = bottom + 34
    rule(draw, left, rule_y, 212, h=10)

    sf = font(42, 500)
    sy = rule_y + 36
    for line in wrap(draw, "Drops, Top 3 and culture — straight to your phone.", sf, 1120):
        draw.text((left, sy), line, font=sf, fill=BODY)
        sy += 56

    footer(draw, left, H - 108, HANDLE_MAIN, size=32)
    save(img, "wa-broadcast-header.png")


def highlight_cover(label, W=1080, H=1080):
    img = background(W, H, start_frac=0.26)
    draw = ImageDraw.Draw(img)
    cx = W // 2
    cy = H // 2

    label_font = font(28, 700)
    label_bbox = draw.textbbox((0, 0), "MAINSTAY TV", font=label_font)
    label_h = label_bbox[3] - label_bbox[1]
    rule_h = 9
    gap1, gap2, gap3 = 42, 30, 32  # text->rule, rule->label, (spare)

    if label == "Top 3":
        size = 280
        gap = 22
        while size > 120:
            tf = font(size, 900)
            ba = draw.textbbox((0, 0), "TOP", font=tf)
            bb = draw.textbbox((0, 0), "3", font=tf)
            if (ba[2] - ba[0]) + gap + (bb[2] - bb[0]) <= 760:
                break
            size -= 2
        tf = font(size, 900)
        ba = draw.textbbox((0, 0), "TOP", font=tf)
        bb = draw.textbbox((0, 0), "3", font=tf)
        text_h = max(ba[3] - ba[1], bb[3] - bb[1])
        block_h = text_h + gap1 + rule_h + gap2 + label_h
        top = cy - block_h // 2
        bottom, _ = draw_paired_word(draw, cx, top, "TOP", "3", max_width=780, start=size, gap=gap)
    else:
        display_label = label.upper()
        tf = fit(draw, display_label, 780, 210, 110)
        b = draw.textbbox((0, 0), display_label, font=tf)
        text_h = b[3] - b[1]
        block_h = text_h + gap1 + rule_h + gap2 + label_h
        top = cy - block_h // 2
        tw = b[2] - b[0]
        draw.text((cx - tw / 2 - b[0], top - b[1]), display_label, font=tf, fill=TEXT)
        bottom = top + text_h

    rule_y = bottom + gap1
    rule(draw, cx - 68, rule_y, 136, h=rule_h)
    center_tracked(draw, cx, rule_y + rule_h + gap2, "MAINSTAY TV", label_font, SOFT, 4.4)

    slug = label.lower().replace(" ", "-")
    save(img, f"highlight-{slug}.png")


def watermark(S=150):
    """Transparent; YouTube renders it over video, so no background plate."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    size = 74
    gap = 4
    while size > 36:
        fnt = font(size, 900)
        mb = draw.textbbox((0, 0), "M", font=fnt)
        sb = draw.textbbox((0, 0), "S", font=fnt)
        total = (mb[2] - mb[0]) + gap + (sb[2] - sb[0])
        if total <= 116:
            break
        size -= 2
    fnt = font(size, 900)
    mb = draw.textbbox((0, 0), "M", font=fnt)
    sb = draw.textbbox((0, 0), "S", font=fnt)
    mw, sw = mb[2] - mb[0], sb[2] - sb[0]
    total = mw + gap + sw
    cap_h = max(mb[3] - mb[1], sb[3] - sb[1])
    x = (S - total) / 2
    top = (S - (cap_h + 16 + 5)) / 2 - 4
    draw.text((x - mb[0], top - mb[1]), "M", font=fnt, fill=(255, 255, 255, 242))
    draw.text((x + mw + gap - sb[0], top - sb[1]), "S", font=fnt, fill=(*BLUE, 255))
    ry = top + cap_h + 16
    draw.rectangle([S / 2 - 32, ry, S / 2 + 32, ry + 5], fill=(*BLUE, 255))
    save(img, "yt-watermark.png")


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
    watermark()
    print("done")


if __name__ == "__main__":
    main()
