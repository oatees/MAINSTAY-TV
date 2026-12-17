"""Generate MainStay TV YouTube channel art.

Renders into brand/graphics/:
  yt-banner.png     2560x1440  (safe area 1546x423 centered; 6 MB cap)
  yt-avatar.png      800x800   (square, shown as a 98 px circle)
  yt-watermark.png   150x150   (transparent, under 1 MB)

The avatar, banner and watermark use the blue-on-ink palette: ink #0B1220,
accent blue #3B8CFF. Running this script cannot restore the old watermark blue.
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand" / "graphics"
FONT_PATH = Path(os.environ.get("MAINSTAY_FONT", "/tmp/fonts/Archivo.ttf"))

INK = (11, 18, 32)
BLUE = (59, 140, 255)
SOFT = (156, 196, 255)
TEXT = (246, 248, 252)
BODY = (199, 211, 230)
MUTED = (131, 149, 176)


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


def center_tracked(draw, cx, y, text, fnt, fill, tracking=3.0):
    w = tracked_width(text, fnt, tracking)
    tracked(draw, (cx - w / 2, y), text, fnt, fill, tracking)
    return w


def background(w: int, h: int, start_frac: float = 0.45) -> Image.Image:
    img = Image.new("RGB", (w, h), INK)
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    start = int(w * start_frac)
    span = max(w - start, 1)
    for x in range(start, w):
        t = (x - start) / span
        wd.line([(x, 0), (x, h)], fill=(*BLUE, int(34 * (t ** 1.3))))
    return Image.alpha_composite(img.convert("RGBA"), wash).convert("RGB")


def draw_paired_word(draw, cx: int, top: int, white_text: str, blue_text: str,
                     max_width: int, start: int, gap: int = 22):
    """Draw white display text plus a blue accent word on one baseline."""
    size = start
    while size > 80:
        wf = font(size)
        wb = draw.textbbox((0, 0), white_text, font=wf)
        bb = draw.textbbox((0, 0), blue_text, font=wf)
        total = (wb[2] - wb[0]) + gap + (bb[2] - bb[0])
        if total <= max_width:
            break
        size -= 2
    wf = font(size)
    wb = draw.textbbox((0, 0), white_text, font=wf)
    bb = draw.textbbox((0, 0), blue_text, font=wf)
    bw = wb[2] - wb[0]
    tw = bb[2] - bb[0]
    total = bw + gap + tw
    x = cx - total / 2
    y = top - min(wb[1], bb[1])
    draw.text((x - wb[0], y), white_text, font=wf, fill=TEXT)
    draw.text((x + bw + gap - bb[0], y), blue_text, font=wf, fill=BLUE)
    bottom = top + max(wb[3] - wb[1], bb[3] - bb[1])
    return bottom, total


def save(img, name):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    img.save(path, "PNG", optimize=True)
    print(f"saved {path.relative_to(ROOT)} ({img.size[0]}x{img.size[1]}, {path.stat().st_size // 1024} KB)")


def banner(W=2560, H=1440):
    """Safe area is 1546x423 centered; everything must sit inside it."""
    img = background(W, H, start_frac=0.42)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 20, H], fill=BLUE)

    cx = W // 2
    safe_h = 423
    safe_top = (H - safe_h) // 2  # 508
    safe_bottom = safe_top + safe_h

    # Small tracked label
    label_font = font(30, 700)
    label_y = safe_top + 58
    center_tracked(draw, cx, label_y, "MAINSTAY  ·  SOUTH AFRICA", label_font, SOFT, 5.4)
    label_bottom = label_y + 30

    # Wordmark: MAINSTAY white + TV blue
    word_top = label_bottom + 26
    word_bottom, _ = draw_paired_word(draw, cx, word_top, "MAINSTAY", "TV",
                                      max_width=1360, start=190, gap=24)

    # Blue rule under the wordmark
    rule_y = word_bottom + 28
    rule_w = 260
    draw.rectangle([cx - rule_w // 2, rule_y, cx + rule_w // 2, rule_y + 8], fill=BLUE)

    # Tagline
    tagline_font = font(39, 500)
    tagline = "Culture, curated. Top 3 every week."
    tag_w = draw.textlength(tagline, font=tagline_font)
    tag_y = rule_y + 34
    draw.text((cx - tag_w / 2, tag_y), tagline, font=tagline_font, fill=BODY)
    tag_bottom = tag_y + 39

    # Handle with blue square, matching the Top 3 footer
    handle_font = font(27, 500)
    handle = "@mainstaytv"
    hw = draw.textlength(handle, font=handle_font)
    sq = 10
    total = sq + 14 + hw
    hx = cx - total / 2
    hy = tag_bottom + 10
    hb = draw.textbbox((hx + sq + 14, hy), handle, font=handle_font)
    mid = (hb[1] + hb[3]) // 2
    draw.rectangle([hx, mid - sq // 2, hx + sq, mid + sq // 2], fill=BLUE)
    draw.text((hx + sq + 14, hy), handle, font=handle_font, fill=MUTED)

    assert hb[3] <= safe_bottom, "banner content exceeds the 1546x423 safe area"
    save(img, "yt-banner.png")


def avatar_image(W=800, H=800):
    """Blue-on-ink MS avatar art, drawn at 800x800 and scaled to other squares."""
    if W != H:
        raise ValueError("avatar art must be square")
    s = W / 800.0
    img = background(W, H, start_frac=0.22)
    draw = ImageDraw.Draw(img)
    cx = W // 2

    bottom, _ = draw_paired_word(
        draw, cx, round(208 * s), "M", "S",
        max_width=round(610 * s), start=round(380 * s), gap=round(10 * s),
    )
    rule_y = bottom + round(46 * s)
    rule_w = round(176 * s)
    draw.rectangle([cx - rule_w // 2, rule_y, cx + rule_w // 2, rule_y + round(10 * s)], fill=BLUE)

    label_font = font(round(26 * s), 700)
    label_y = rule_y + round(32 * s)
    center_tracked(draw, cx, label_y, "MAINSTAY TV", label_font, SOFT, 4.0 * s)
    return img


def avatar(W=800, H=800):
    """Reads at 98 px, so keep it to a monogram."""
    img = avatar_image(W, H)
    save(img, "yt-avatar.png")


def watermark(S=150):
    """Transparent watermark: white M, blue S, blue rule from the shared BLUE constant."""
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
    banner()
    avatar()
    watermark()
    print("done")


if __name__ == "__main__":
    main()
