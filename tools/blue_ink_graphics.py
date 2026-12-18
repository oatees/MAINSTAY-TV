"""Shared Blue on Ink drawing helpers for the W51 graphics scripts.

Palette, Archivo type, tracked labels, sticker tags, lockups, footers and
real-frame extraction/cropping. Design authority: DESIGN.md.
"""
from __future__ import annotations

import os
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "design" / "spotlights" / "ara-africa" / "assets" / "fonts"
CACHE_DIR = ROOT / ".tools_cache" / "w51_graphics"

# Blue on Ink palette.
INK = (11, 18, 32)
BLUE = (59, 140, 255)
BLUE_SOFT = (156, 196, 255)
PAPER = (246, 248, 252)
BODY = (199, 211, 230)
MUTED = (131, 149, 176)
RULE = (34, 49, 74)

MAINSTAY_FONT = os.environ.get("MAINSTAY_FONT")


@lru_cache(maxsize=None)
def font(size: int, weight: int = 900) -> ImageFont.FreeTypeFont:
    """Bundled static Archivo, or a variable Archivo via MAINSTAY_FONT."""
    size = int(size)
    if MAINSTAY_FONT and Path(MAINSTAY_FONT).exists():
        f = ImageFont.truetype(MAINSTAY_FONT, size)
        try:
            f.set_variation_by_axes([weight, 100])
        except Exception:
            pass
        return f
    static = "Archivo-900.ttf" if weight >= 800 else "Archivo-700.ttf" if weight >= 600 else "Archivo-400.ttf"
    return ImageFont.truetype(str(FONT_DIR / static), size)


def tracked_width(text: str, fnt: ImageFont.FreeTypeFont, tracking: float) -> float:
    return sum(fnt.getlength(ch) for ch in text) + tracking * max(len(text) - 1, 0)


def tracked(draw: ImageDraw.ImageDraw, xy, text: str, fnt, fill, tracking: float = 3.0,
            baseline: bool = False) -> float:
    """Draw letter-spaced text; xy is the top-left (or baseline-left) corner."""
    x, y = xy
    for ch in text:
        if baseline:
            draw.text((x, y), ch, font=fnt, fill=fill, anchor="ls")
        else:
            draw.text((x, y), ch, font=fnt, fill=fill)
        x += fnt.getlength(ch) + tracking
    return x


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, max_width: float) -> list[str]:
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


def fit(draw: ImageDraw.ImageDraw, text: str, max_width: float, start: int, minimum: int = 20,
        weight: int = 900) -> ImageFont.FreeTypeFont:
    size = start
    while size > minimum and draw.textlength(text, font=font(size, weight)) > max_width:
        size -= 1
    return font(size, weight)


def fit_tracked(draw: ImageDraw.ImageDraw, lines, max_width: float, start: int, minimum: int = 24,
                weight: int = 900, tracking_em: float = -0.03) -> ImageFont.FreeTypeFont:
    """Largest Archivo size where every line fits max_width at tracking_em."""
    size = start
    while size > minimum:
        f = font(size, weight)
        t = tracking_em * size
        if max(tracked_width(line, f, t) for line in lines) <= max_width:
            return f
        size -= 1
    return font(minimum, weight)


def background(w: int, h: int) -> Image.Image:
    """Ink field with the soft blue wash entering from the right side."""
    img = Image.new("RGB", (w, h), INK)
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    start = int(w * 0.48)
    span = max(w - start, 1)
    for x in range(start, w):
        t = (x - start) / span
        wd.line([(x, 0), (x, h)], fill=(*BLUE, int(30 * (t ** 1.3))))
    return Image.alpha_composite(img.convert("RGBA"), wash).convert("RGB")


def sticker_width(text: str, size: int = 22, tracking: float = 0.1) -> int:
    fnt = font(size, 800)
    return int(tracked_width(text, fnt, size * tracking) + 44)


def sticker(img: Image.Image, x: int, y: int, text: str, size: int = 22, angle: float = -4.0) -> tuple[int, int]:
    """Flat blue sticker tag, ink caps, rotated square-cornered rectangle."""
    fnt = font(size, 800)
    tracking = size * 0.1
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


def lockup(draw: ImageDraw.ImageDraw, x: int, y: int, size: int = 22, square: int = 15,
           text: str = "MAINSTAY TV", fill=BLUE_SOFT):
    """Blue square plus tracked soft-blue caps, top-left."""
    draw.rectangle([x, y + int(size * 0.1), x + square, y + int(size * 0.1) + square], fill=BLUE)
    tracked(draw, (x + square + 14, y), text, font(size, 700), fill, size * 0.16)


def footer(draw: ImageDraw.ImageDraw, x: int, y: int, handle: str, size: int = 26,
           fill=MUTED, square: int = 9):
    fnt = font(size, 500)
    draw.rectangle([x, y + size * 0.42, x + square, y + size * 0.42 + square], fill=BLUE)
    draw.text((x + square + 14, y), handle, font=fnt, fill=fill)


def extract_frame(source: Path, at: float, tag: str) -> Image.Image:
    """Pull one real full-resolution frame from a source clip via ffmpeg."""
    import imageio_ffmpeg

    ffmpeg = os.environ.get("FFMPEG") or imageio_ffmpeg.get_ffmpeg_exe()
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    out = CACHE_DIR / f"{tag}.png"
    proc = subprocess.run(
        [ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
         "-ss", f"{at:.2f}", "-i", str(source), "-frames:v", "1", str(out)],
        capture_output=True, text=True,
    )
    if proc.returncode != 0 or not out.exists():
        raise SystemExit(f"ffmpeg could not extract {source} @ {at:.2f}s:\n{proc.stderr[-800:]}")
    return Image.open(out).convert("RGB")


def cover_crop(img: Image.Image, w: int, h: int, focus=(0.5, 0.5), zoom: float = 1.0) -> Image.Image:
    """Fill a w x h area from img, cropping (never stretching) around focus."""
    iw, ih = img.size
    target_ar = w / h
    src_ar = iw / ih
    if src_ar > target_ar:
        cw, ch = ih * target_ar, ih
    else:
        cw, ch = iw, iw / target_ar
    cw, ch = cw / zoom, ch / zoom
    left = max(0.0, min(iw - cw, focus[0] * iw - cw / 2))
    top = max(0.0, min(ih - ch, focus[1] * ih - ch / 2))
    crop = (round(left), round(top), round(left + cw), round(top + ch))
    return img.crop(crop).resize((w, h), Image.LANCZOS)


def frame_band(source: Path, at: float, tag: str, w: int, h: int, focus=(0.5, 0.5),
               zoom: float = 1.0) -> Image.Image:
    return cover_crop(extract_frame(source, at, tag), w, h, focus, zoom)
