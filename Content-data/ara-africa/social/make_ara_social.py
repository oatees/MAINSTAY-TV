"""Generate the ARA AFRICA social kit on the MainStay Blue-on-Ink system.

Every surface uses the same palette, Archivo type and poster parts:
ink field, blue edge bar, lockup, one sticker tag, hero words, blue rule,
footer handle. Photography is taken from the cleared ARA AFRICA sources in
Content-data/ara-africa/research (rights confirmed by ARA AFRICA).

Outputs (Content-data/ara-africa/social/):
  yt-thumbnail-1280x720.png        YouTube thumbnail
  shorts-cover-1080x1920.png       YouTube Shorts cover
  tiktok-cover-1080x1920.png       TikTok cover
  ig-feed-1080x1080.png            Instagram feed
  ig-feed-1080x1350.png            Instagram feed (portrait)
  ig-story-1080x1920.png          Instagram Story / Reel cover
  wa-status-1080x1920.png         WhatsApp Status
  wa-channel-header-1910x1000.png  WhatsApp Channel header

Run:  python make_ara_social.py
"""

from __future__ import annotations

import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
RES = os.path.join(ROOT, "Content-data", "ara-africa", "research")
OUT = os.path.join(ROOT, "Content-data", "ara-africa", "social")
FONT_DIR = os.path.join(ROOT, "design", "spotlights", "ara-africa", "assets", "fonts")
F900 = os.path.join(FONT_DIR, "Archivo-900.ttf")
F700 = os.path.join(FONT_DIR, "Archivo-700.ttf")
F400 = os.path.join(FONT_DIR, "Archivo-400.ttf")

FFMPEG = (
    r"C:\Users\otsil\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
)

INK = (11, 18, 32)
BLUE = (59, 140, 255)
SOFT = (156, 196, 255)
PAPER = (246, 248, 252)
BODY = (199, 211, 230)
MUTED = (131, 149, 176)
RULE = (34, 49, 74)

HANDLE = "@mainstaytv"
HANDLE_TT = "@mainstaytv267"

BASE_OUT = OUT

# Same layout, same one-accent rule; only the accent family changes.
PALETTES: dict[str, dict[str, tuple[int, int, int]]] = {
    "blue": dict(accent=BLUE, soft=SOFT, paper=PAPER, body=BODY, muted=MUTED, rule=RULE),
    "gold": dict(accent=(224, 165, 38), soft=(242, 206, 139), paper=(251, 246, 234),
                 body=(229, 217, 198), muted=(166, 149, 126), rule=(58, 46, 28)),
    "mono": dict(accent=(236, 240, 246), soft=(199, 211, 230), paper=(255, 255, 255),
                 body=(203, 211, 224), muted=(140, 150, 168), rule=(58, 70, 88)),
}


def use_palette(name: str) -> None:
    global BLUE, SOFT, PAPER, BODY, MUTED, RULE, OUT
    p = PALETTES[name]
    BLUE, SOFT, PAPER, BODY, MUTED, RULE = (
        p["accent"], p["soft"], p["paper"], p["body"], p["muted"], p["rule"])
    OUT = BASE_OUT if name == "blue" else os.path.join(BASE_OUT, name)

_fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


def tracked(draw: ImageDraw.ImageDraw, xy, text, fnt, fill, tracking=0.0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking


def tracked_width(text: str, fnt, tracking: float) -> float:
    return sum(fnt.getlength(ch) + tracking for ch in text) - tracking


def wrap(draw, text, fnt, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if draw.textlength(candidate, font=fnt) <= max_width or not line:
            line = candidate
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def fit(text: str, path: str, max_width: int, start: int, minimum: int) -> ImageFont.FreeTypeFont:
    size = start
    while size > minimum and font(path, size).getlength(text) > max_width:
        size -= 2
    return font(path, size)


def frame(video_id: str, seconds: float, out: str) -> str:
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if not os.path.exists(out):
        subprocess.run(
            [FFMPEG, "-y", "-loglevel", "error", "-ss", str(seconds),
             "-i", os.path.join(RES, video_id, "video.mkv"),
             "-frames:v", "1", "-q:v", "2", out],
            check=True,
        )
    return out


def cover(img: Image.Image, w: int, h: int) -> Image.Image:
    scale = max(w / img.width, h / img.height)
    resized = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    left = (resized.width - w) // 2
    top = (resized.height - h) // 2
    return resized.crop((left, top, left + w, top + h))


def photo(video_id: str, seconds: float, w: int, h: int) -> Image.Image:
    path = frame(video_id, seconds,
                 os.path.join(BASE_OUT, "_frames", f"{video_id}-{int(seconds):04d}.jpg"))
    return cover(Image.open(path).convert("RGB"), w, h)


def shade(img: Image.Image, w: int, h: int, strength: float = 1.0) -> Image.Image:
    """Ink veil: heavier at the bottom so captions stay readable."""
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for y in range(h):
        t = y / max(1, h - 1)
        a = int((70 + 150 * t * t) * strength)
        d.line([(0, y), (w, y)], fill=INK + (a,))
    return Image.alpha_composite(img.convert("RGBA"), layer)


def base(w: int, h: int, video_id: str, seconds: float, strength: float = 1.0) -> Image.Image:
    img = shade(photo(video_id, seconds, w, h), w, h, strength)
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    wash_w = int(w * 0.30)
    for i in range(wash_w):                      # soft right wash, no seam
        a = int(52 * (i / wash_w) ** 2)
        wd.line([(w - wash_w + i, 0), (w - wash_w + i, h)], fill=INK + (a,))
    img = Image.alpha_composite(img, wash)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 18, h], fill=BLUE)              # edge bar
    return img


def lockup(d: ImageDraw.ImageDraw, x: int, y: int, size: int = 26):
    square = int(size * 0.62)
    d.rectangle([x, y + 4, x + square, y + 4 + square], fill=BLUE)
    tracked(d, (x + square + 14, y), "MAINSTAY TV", font(F700, size), SOFT, 0.14 * size)


def sticker(d: ImageDraw.ImageDraw, cx: int, cy: int, text: str, size: int = 30):
    fnt = font(F900, size)
    tw = fnt.getlength(text)
    pad_x, pad_y = int(size * 0.55), int(size * 0.34)
    tile = Image.new("RGBA", (int(tw + pad_x * 2), int(size + pad_y * 2)), BLUE + (255,))
    td = ImageDraw.Draw(tile)
    td.text((pad_x, pad_y - int(size * 0.12)), text, font=fnt, fill=INK)
    tile = tile.rotate(-4, expand=True, resample=Image.BICUBIC)
    d._image.paste(tile, (cx - tile.width // 2, cy - tile.height // 2), tile)


def hero(d: ImageDraw.ImageDraw, x: int, y: int, lines: list[tuple[str, tuple]], start: int,
         max_width: int, minimum: int, lead: float = 0.86):
    for text, color in lines:
        fnt = fit(text, F900, max_width, start, minimum)
        d.text((x, y), text, font=fnt, fill=color)
        y += int(fnt.size * lead)
    return y


def rule(d: ImageDraw.ImageDraw, x: int, y: int, w: int = 180, h: int = 8):
    d.rectangle([x, y, x + w, y + h], fill=BLUE)


def footer(d: ImageDraw.ImageDraw, x: int, y: int, handle: str, size: int = 26):
    square = int(size * 0.62)
    d.rectangle([x, y + 4, x + square, y + 4 + square], fill=BLUE)
    tracked(d, (x + square + 14, y), handle, font(F700, size), MUTED, 0.12 * size)


def tagline(d: ImageDraw.ImageDraw, x: int, y: int, text: str, size: int = 28):
    tracked(d, (x, y), text.upper(), font(F700, size), SOFT, 0.16 * size)


def save(img: Image.Image, name: str) -> str:
    path = os.path.join(OUT, name)
    os.makedirs(OUT, exist_ok=True)
    img.convert("RGB").save(path, quality=95)
    return path


# ---------------------------------------------------------------- surfaces

def yt_thumbnail():
    w, h = 1280, 720
    img = base(w, h, "hAtj86ln-YY", 84, 1.05)
    d = ImageDraw.Draw(img)
    lockup(d, 56, 48)
    sticker(d, 1140, 90, "SPOTLIGHT")
    y = hero(d, 56, 200, [("ARA", PAPER), ("AFRICA", BLUE)], 168, 900, 84)
    rule(d, 60, y + 28)
    tagline(d, 60, y + 64, "3 songs, 3 worlds")
    footer(d, 56, h - 84, HANDLE)
    return save(img, "yt-thumbnail-1280x720.png")


def vertical(name: str, video_id: str, seconds: float, hero_lines, kicker: str,
             handle: str, sticker_text: str, tag: str):
    w, h = 1080, 1920
    img = base(w, h, video_id, seconds, 1.0)
    d = ImageDraw.Draw(img)
    lockup(d, 64, 96, 28)
    sticker(d, 860, 170, sticker_text, 34)
    kicker_font = font(F700, 30)
    tracked(d, (68, 980), kicker.upper(), kicker_font, SOFT, 4.2)
    y = hero(d, 64, 1030, hero_lines, 210, 952, 84)
    rule(d, 68, y + 36, 200, 9)
    tagline(d, 68, y + 82, tag, 30)
    footer(d, 64, h - 150, handle, 28)
    d.rectangle([0, h - 22, w, h], fill=BLUE)  # ticker edge
    return save(img, name)


def ig_square():
    w, h = 1080, 1080
    img = base(w, h, "MpjVgZt7EvU", 155, 1.0)
    d = ImageDraw.Draw(img)
    lockup(d, 56, 48, 24)
    sticker(d, 900, 80, "HERE TO STAY", 26)
    hero(d, 52, 400, [("ARA", PAPER), ("AFRICA", BLUE)], 150, 940, 80)
    rule(d, 56, 690, 160, 8)
    tagline(d, 56, 722, "New music, with context", 26)
    footer(d, 56, h - 78, HANDLE, 24)
    return save(img, "ig-feed-1080x1080.png")


def ig_portrait():
    w, h = 1080, 1350
    img = base(w, h, "MpjVgZt7EvU", 20, 1.0)
    d = ImageDraw.Draw(img)
    lockup(d, 56, 48, 24)
    sticker(d, 890, 80, "SPOTLIGHT", 26)
    hero(d, 52, 620, [("ARA", PAPER), ("AFRICA", BLUE)], 160, 940, 80)
    rule(d, 56, 930, 160, 8)
    tagline(d, 56, 962, "The light does the acting", 26)
    footer(d, 56, h - 78, HANDLE, 24)
    return save(img, "ig-feed-1080x1350.png")


def wa_channel_header():
    w, h = 1910, 1000
    img = base(w, h, "hAtj86ln-YY", 2, 1.0)
    d = ImageDraw.Draw(img)
    lockup(d, 72, 64, 30)
    hero(d, 68, 380, [("ARA AFRICA", PAPER)], 170, 1200, 90)
    rule(d, 72, 580, 220, 9)
    tagline(d, 72, 620, "New music, with context", 32)
    footer(d, 72, h - 110, HANDLE, 28)
    return save(img, "wa-channel-header-1910x1000.png")


def main() -> list[str]:
    out = []
    for palette in PALETTES:
        use_palette(palette)
        os.makedirs(OUT, exist_ok=True)
        out.extend(render_surfaces())
    return out


def render_surfaces() -> list[str]:
    out = []
    out.append(yt_thumbnail())
    out.append(vertical("shorts-cover-1080x1920.png", "MpjVgZt7EvU", 45,
                        [("ARA", PAPER), ("AFRICA", BLUE)], "Artist spotlight",
                        HANDLE, "3 SONGS", "New music, with context"))
    out.append(vertical("tiktok-cover-1080x1920.png", "8PCruxdKVbw", 110,
                        [("ARA", PAPER), ("AFRICA", BLUE)], "Artist spotlight",
                        HANDLE_TT, "HERE TO STAY", "One mic. One take."))
    out.append(ig_square())
    out.append(ig_portrait())
    out.append(vertical("ig-story-1080x1920.png", "8PCruxdKVbw", 3,
                        [("ARA", PAPER), ("AFRICA", BLUE)], "Artist spotlight",
                        HANDLE, "NEW DROP", "Badimo Ba Mpitsa"))
    out.append(vertical("wa-status-1080x1920.png", "hAtj86ln-YY", 52,
                        [("ARA", PAPER), ("AFRICA", BLUE)], "Artist spotlight",
                        HANDLE, "WATCH NOW", "Kalahari Freestyle"))
    out.append(wa_channel_header())
    for p in out:
        print(p)
    return out


if __name__ == "__main__":
    main()
