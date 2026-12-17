"""Mock up the MainStay TV avatar and YouTube banner in blue on ink.

Matches the blue-on-ink Top 3 card: ink field, soft blue wash, heavy Archivo,
white display type with one blue accent, and a blue edge bar.

Run:
    python3 tools/make_avatar_banner_mockups.py
Outputs in design/mockups/:
    avatar-blue-ink.png    800x800    YouTube avatar (shown as a circle)
    banner-blue-ink.png    2560x1440  YouTube banner (1546x423 safe area)
"""
from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "design" / "mockups"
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


def make_banner():
    w, h = 2560, 1440
    img = background(w, h, start_frac=0.42)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 20, h], fill=BLUE)

    cx = w // 2
    safe_h = 423
    safe_top = (h - safe_h) // 2  # 508
    safe_bottom = safe_top + safe_h

    # Small tracked label
    label_font = font(30, 700)
    label_y = safe_top + 58
    center_tracked(draw, cx, label_y, "MAINSTAY  ·  SOUTH AFRICA", label_font, SOFT, 5.4)
    label_bottom = label_y + 30

    # Wordmark: MAINSTAY white + TV blue
    word_top = label_bottom + 26
    word_bottom, word_width = draw_paired_word(draw, cx, word_top, "MAINSTAY", "TV",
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

    footer_bottom = hb[3]
    assert footer_bottom <= safe_bottom, "banner content exceeds the safe area"

    path = OUT / "banner-blue-ink.png"
    img.save(path, "PNG", optimize=True)
    print(f"saved {path.relative_to(ROOT)} ({w}x{h}, wordmark {word_width:.0f}px)")
    return path


def make_avatar():
    w, h = 800, 800
    img = background(w, h, start_frac=0.22)
    draw = ImageDraw.Draw(img)
    cx = w // 2

    # Monogram: M white + S blue, mirroring TOP + 3
    bottom, total = draw_paired_word(draw, cx, 208, "M", "S", max_width=610, start=380, gap=10)
    # Tighten the pair slightly: redraw with tighter spacing if needed is handled by gap.
    rule_y = bottom + 46
    rule_w = 176
    draw.rectangle([cx - rule_w // 2, rule_y, cx + rule_w // 2, rule_y + 10], fill=BLUE)

    label_font = font(26, 700)
    label_y = rule_y + 32
    center_tracked(draw, cx, label_y, "MAINSTAY TV", label_font, SOFT, 4.0)

    path = OUT / "avatar-blue-ink.png"
    img.save(path, "PNG", optimize=True)
    print(f"saved {path.relative_to(ROOT)} ({w}x{h}, monogram {total:.0f}px)")
    return path


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    make_avatar()
    make_banner()
