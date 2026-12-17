"""Render the Flow Jones Jr. / 4Sho social promo card set.

Outputs (in this folder):
    tiktok-1080x1920.png      TikTok cover / IG Story
    instagram-1080x1350.png   Instagram feed
    whatsapp-1080x1080.png    WhatsApp status / channel
    youtube-1280x720.png      YouTube thumbnail / community

The hero still is pulled from the finished 45s cut (the 16:9 footage band at
y=480..1088, so the burned-in captions never enter the card).
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV")
HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
CUT = PROJECT / "4sho-45s.mp4"
FONT_DIR = ROOT / "design" / "spotlights" / "ara-africa" / "assets" / "fonts"
ASSETS = HERE / "assets"
ASSETS.mkdir(exist_ok=True)

FFMPEG = (
    r"C:\Users\otsil\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
)

INK = (17, 24, 39)
PAPER = (255, 255, 255)
BLUE = (37, 99, 235)
SLATE = (203, 213, 225)
LINE = (255, 255, 255, 107)

STILL_T = "14.0"

BRAND = "MAINSTAY TV"
SERIES = "SONG BREAKDOWN"
LOCKUP = [("FLOW JONES JR.", PAPER), ("  /  ", SLATE), ("4SHO", SLATE)]
FEAT = "FEAT. YUNG TYRAN"
META = "FLOW JONES JR. / 4SHO"
DISPLAY = [("OKAY FOR", SLATE), ("SURE", PAPER)]
SUBLINE = "SAME BEAT. BETTER VERSE."
CTA_TEXT = "WATCH THE BREAKDOWN"
HANDLE = "@MAINSTAYTV"


def font(weight: int, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / f"Archivo-{weight}.ttf"), size)


def cap_h(f: ImageFont.FreeTypeFont) -> int:
    return f.getbbox("H")[3]


def text_width(text: str, f: ImageFont.FreeTypeFont, tracking: float = 0.0) -> float:
    if not text:
        return 0.0
    return sum(f.getlength(ch) for ch in text) + tracking * (len(text) - 1)


def draw_tracked(d: ImageDraw.ImageDraw, x: float, baseline: float, text: str,
                 f: ImageFont.FreeTypeFont, fill, tracking: float = 0.0) -> float:
    for ch in text:
        d.text((x, baseline), ch, font=f, fill=fill, anchor="ls")
        x += f.getlength(ch) + tracking
    return x


def draw_spans(d: ImageDraw.ImageDraw, x: float, baseline: float, spans,
               f: ImageFont.FreeTypeFont, tracking: float) -> float:
    for text, color in spans:
        for ch in text:
            d.text((x, baseline), ch, font=f, fill=color, anchor="ls")
            x += f.getlength(ch) + tracking
    return x


def fit_size(lines: list[str], max_size: int, max_width: float,
             weight: int = 900, tracking_factor: float = -0.045) -> int:
    size = max_size
    while size > 28:
        f = font(weight, size)
        tracking = size * tracking_factor
        widest = max(text_width(line, f, tracking) for line in lines)
        if widest <= max_width:
            return size
        size -= 2
    return size


def cover_crop(img: Image.Image, bw: int, bh: int,
               focus_x: float = 0.5, focus_y: float = 0.5) -> Image.Image:
    iw, ih = img.size
    scale = max(bw / iw, bh / ih)
    nw, nh = round(iw * scale), round(ih * scale)
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = round((nw - bw) * focus_x)
    top = round((nh - bh) * focus_y)
    return resized.crop((left, top, left + bw, top + bh))


def extract_still() -> Path:
    out = ASSETS / "still-1080x608.png"
    subprocess.run([
        FFMPEG, "-y", "-loglevel", "error",
        "-ss", STILL_T, "-i", str(CUT), "-frames:v", "1",
        "-vf", "crop=1080:608:0:480", str(out),
    ], check=True)
    return out


def draw_play(d: ImageDraw.ImageDraw, x: float, y: float, size: float,
              fill=BLUE) -> None:
    d.polygon([
        (x + size * 8 / 24, y + size * 5.2 / 24),
        (x + size * 19 / 24, y + size * 12 / 24),
        (x + size * 8 / 24, y + size * 18.8 / 24),
    ], fill=fill)


def draw_topbar(d: ImageDraw.ImageDraw, canvas_w: int, cfg: dict) -> None:
    gutter = cfg["gutter"]
    top = cfg["topbar_top"]

    sf = font(700, cfg["series_size"])
    st = cfg["series_size"] * 0.14
    sw = text_width(SERIES, sf, st)
    pad_x = round(cfg["series_size"] * 0.95)
    pad_y = round(cfg["series_size"] * 0.72)
    s_cap = cap_h(sf)
    tag_w = sw + 2 * pad_x
    tag_h = s_cap + 2 * pad_y
    x1 = canvas_w - gutter
    x0 = x1 - tag_w
    y0 = top
    y1 = y0 + tag_h
    d.rounded_rectangle([round(x0), y0, round(x1), y1], radius=2,
                        outline=LINE, width=2)
    draw_tracked(d, x0 + pad_x, y0 + pad_y + s_cap, SERIES, sf, PAPER, st)

    bf = font(700, cfg["brand_size"])
    bt = cfg["brand_size"] * 0.10
    b_cap = cap_h(bf)
    sq = round(cfg["brand_size"] * 0.62)
    cy = (y0 + y1) / 2
    sq_y0 = round(cy - sq / 2)
    d.rectangle([gutter, sq_y0, gutter + sq, sq_y0 + sq], fill=BLUE)
    bx = gutter + sq + round(cfg["brand_size"] * 0.77)
    baseline = round(cy + b_cap / 2)
    draw_tracked(d, bx, baseline, BRAND, bf, PAPER, bt)


def cta_metrics(cfg: dict):
    cf = font(700, cfg["cta_size"])
    c_cap = cap_h(cf)
    ct = cfg["cta_size"] * 0.06
    cw_text = text_width(CTA_TEXT, cf, ct)
    h = c_cap + 2 * cfg["cta_pad_y"]
    w = cfg["cta_pad_x"] + cfg["icon"] + cfg["icon_gap"] + cw_text + cfg["cta_pad_x"]
    return cf, c_cap, ct, w, h


def draw_cta(d: ImageDraw.ImageDraw, x: float, y_top: float, cfg: dict):
    cf, c_cap, ct, w, h = cta_metrics(cfg)
    d.rounded_rectangle([round(x), y_top, round(x + w), y_top + h],
                        radius=3, fill=PAPER)
    icon = cfg["icon"]
    ix = x + cfg["cta_pad_x"]
    iy = y_top + (h - icon) / 2
    draw_play(d, ix, iy, icon)
    tx = ix + icon + cfg["icon_gap"]
    baseline = y_top + cfg["cta_pad_y"] + c_cap
    draw_tracked(d, tx, baseline, CTA_TEXT, cf, INK, ct)
    return w, h


def draw_hero(d: ImageDraw.ImageDraw, x: float, max_width: float,
              bottom_y: float, cfg: dict, include_meta: bool = True) -> float:
    dlines = [t for t, _ in DISPLAY]
    dsize = fit_size(dlines, cfg["display_size"], max_width, 900, -0.045)
    df = font(900, dsize)
    dtrack = dsize * -0.045
    dcap = cap_h(df)
    lead = round(dsize * 0.87)

    mf = font(700, cfg["meta_size"])
    mtrack = cfg["meta_size"] * 0.14
    mcap = cap_h(mf)

    sf = font(700, cfg["sub_size"])
    st = cfg["sub_size"] * 0.08
    scap = cap_h(sf)

    _, _, _, cta_w, cta_h = cta_metrics(cfg)
    display_h = dcap + (len(DISPLAY) - 1) * lead

    total = (
        cfg["rule_h"] + cfg["rule_gap"]
        + ((mcap + cfg["meta_gap"]) if include_meta else 0)
        + display_h + cfg["display_gap"]
        + scap + cfg["sub_gap"]
        + cta_h
    )
    top = bottom_y - total

    d.rectangle([round(x), round(top), round(x + cfg["rule_w"]),
                 round(top + cfg["rule_h"])], fill=BLUE)
    y = top + cfg["rule_h"] + cfg["rule_gap"]

    if include_meta:
        baseline = y + mcap
        draw_tracked(d, x, baseline, META, mf, SLATE, mtrack)
        y = baseline + cfg["meta_gap"]

    for i, (line, color) in enumerate(DISPLAY):
        baseline = y + dcap + i * lead
        draw_tracked(d, x, baseline, line, df, color, dtrack)
    y += display_h + cfg["display_gap"]

    sub_baseline = y + scap
    draw_tracked(d, x, sub_baseline, SUBLINE, sf, SLATE, st)
    y = sub_baseline + cfg["sub_gap"]

    cta_w, cta_h = draw_cta(d, x, y, cfg)
    hf = font(700, cfg["handle_size"])
    ht = cfg["handle_size"] * 0.10
    hcap = cap_h(hf)
    hx = x + cta_w + cfg["gap_handle"]
    hbaseline = round(y + cta_h / 2 + hcap / 2)
    draw_tracked(d, hx, hbaseline, HANDLE, hf, SLATE, ht)
    return top


def make_postcard(W: int, H: int, cfg: dict, still: Image.Image,
                  include_meta: bool = True, with_lockup: bool = False) -> Image.Image:
    img = Image.new("RGB", (W, H), INK)
    img.paste(still, (0, cfg["band_y"]))
    d = ImageDraw.Draw(img)

    if with_lockup:
        lf = font(900, cfg["lockup_size"])
        ltrack = cfg["lockup_size"] * -0.02
        lcap = cap_h(lf)
        baseline = cfg["lockup_baseline"]
        bar_x = cfg["gutter"] - 20
        d.rectangle([bar_x, baseline - lcap - 8, bar_x + 6, baseline + 12], fill=BLUE)
        draw_spans(d, cfg["gutter"], baseline, LOCKUP, lf, ltrack)
        if FEAT:
            ff = font(700, cfg["feat_size"])
            ft = cfg["feat_size"] * 0.14
            draw_tracked(d, cfg["gutter"], cfg["feat_baseline"], FEAT, ff, SLATE, ft)

    draw_topbar(d, W, cfg)
    draw_hero(d, cfg["gutter"], W - 2 * cfg["gutter"], H - cfg["bottom"], cfg,
              include_meta=include_meta)
    return img


def make_youtube(still: Image.Image) -> Image.Image:
    W, H = 1280, 720
    cfg = CFG_YOUTUBE
    img = Image.new("RGB", (W, H), INK)

    photo_w = W - cfg["photo_x"]
    photo = cover_crop(still, photo_w, H, cfg["focus_x"], cfg["focus_y"])
    img.paste(photo, (cfg["photo_x"], 0))

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    blend = cfg["blend_w"]
    for i in range(blend):
        a = int(255 * (1 - i / blend) ** 1.25)
        od.line([(cfg["photo_x"] + i, 0), (cfg["photo_x"] + i, H)], fill=INK + (a,))
    top_scrim = 170
    for y in range(top_scrim):
        a = int(125 * (1 - y / top_scrim) ** 1.6)
        od.line([(0, y), (W, y)], fill=INK + (a,))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    d = ImageDraw.Draw(img)
    draw_topbar(d, W, cfg)
    draw_hero(d, cfg["gutter"], cfg["max_width"], H - cfg["bottom"], cfg,
              include_meta=True)
    return img


CFG_1920 = {
    "gutter": 76, "topbar_top": 70, "brand_size": 26, "series_size": 22,
    "band_y": 480, "lockup_size": 64, "lockup_baseline": 330,
    "feat_size": 26, "feat_baseline": 382,
    "bottom": 142,
    "rule_w": 132, "rule_h": 9, "rule_gap": 40,
    "meta_size": 29, "meta_gap": 26,
    "display_size": 150, "display_gap": 36,
    "sub_size": 38, "sub_gap": 46,
    "cta_size": 33, "cta_pad_y": 30, "cta_pad_x": 44, "icon": 30, "icon_gap": 18,
    "handle_size": 26, "gap_handle": 30,
}

CFG_1350 = {
    "gutter": 64, "topbar_top": 52, "brand_size": 24, "series_size": 20,
    "band_y": 170, "bottom": 92,
    "rule_w": 108, "rule_h": 7, "rule_gap": 28,
    "meta_size": 24, "meta_gap": 18,
    "display_size": 118, "display_gap": 24,
    "sub_size": 30, "sub_gap": 30,
    "cta_size": 28, "cta_pad_y": 24, "cta_pad_x": 34, "icon": 26, "icon_gap": 14,
    "handle_size": 22, "gap_handle": 24,
}

CFG_1080 = {
    "gutter": 56, "topbar_top": 36, "brand_size": 21, "series_size": 18,
    "band_y": 96, "bottom": 46,
    "rule_w": 96, "rule_h": 6, "rule_gap": 18,
    "meta_size": 20, "meta_gap": 10,
    "display_size": 84, "display_gap": 14,
    "sub_size": 24, "sub_gap": 18,
    "cta_size": 22, "cta_pad_y": 18, "cta_pad_x": 26, "icon": 21, "icon_gap": 11,
    "handle_size": 18, "gap_handle": 18,
}

CFG_YOUTUBE = {
    "gutter": 56, "topbar_top": 34, "brand_size": 22, "series_size": 17,
    "photo_x": 620, "blend_w": 180, "focus_x": 0.5, "focus_y": 0.5,
    "max_width": 540, "bottom": 54,
    "rule_w": 92, "rule_h": 6, "rule_gap": 20,
    "meta_size": 19, "meta_gap": 12,
    "display_size": 88, "display_gap": 18,
    "sub_size": 23, "sub_gap": 22,
    "cta_size": 21, "cta_pad_y": 17, "cta_pad_x": 24, "icon": 20, "icon_gap": 10,
    "handle_size": 17, "gap_handle": 18,
}


def main() -> None:
    still = Image.open(extract_still()).convert("RGB")

    cards = {
        "tiktok-1080x1920.png": make_postcard(1080, 1920, CFG_1920, still,
                                               include_meta=False, with_lockup=True),
        "instagram-1080x1350.png": make_postcard(1080, 1350, CFG_1350, still),
        "whatsapp-1080x1080.png": make_postcard(1080, 1080, CFG_1080, still),
        "youtube-1280x720.png": make_youtube(still),
    }
    for name, img in cards.items():
        path = HERE / name
        img.save(path, optimize=True)
        print("wrote", path, img.size)


if __name__ == "__main__":
    main()
