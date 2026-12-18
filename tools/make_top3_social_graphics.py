"""Generate the weekly W51 Top 3 social graphics from real source frames.

Blue on Ink identity: ink #0B1220, accent blue #3B8CFF, soft blue #9CC4FF,
Archivo, square corners, no shadows. Each card keeps the DESIGN.md Top 3
hierarchy and adds the week's three cleared source frames as a full-bleed
16:9 triptych in editor order (01 Gino Luka, 02 MACK., 03 ZIS & The Curator).

Edit WEEK / FRAMES / TRACKS for the next episode, then run:
    python tools/make_top3_social_graphics.py
    python tools/make_top3_social_graphics.py --only tiktok

Outputs in brand/graphics/:
    yt-top3-<WEEK>.png        1280x720  YouTube thumbnail
    ig-top3-<WEEK>.png        1080x1350 Instagram feed
    tiktok-top3-<WEEK>.png    1080x1920 TikTok cover / Story
    whatsapp-top3-<WEEK>.png  1080x1080 WhatsApp
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from blue_ink_graphics import (
    BLUE, BLUE_SOFT, BODY, MUTED, PAPER, RULE,
    background, fit, font, footer, frame_band, lockup, sticker,
    sticker_width, tracked,
)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand" / "graphics"

WEEK = "2026-W51"
DISPLAY_WEEK = "WEEK 51"
CATEGORY = "SA HIP-HOP"
SUBLINE = "NEW TOP 3 EVERY WEEK"
LOCKUP_TEXT = "MAINSTAY · WEEKLY TOP 3"

HANDLE_YT = "@mainstaytv"
HANDLE_IG = "@mainstaytv"
HANDLE_TIKTOK = "@mainstaytv267"
HANDLE_WA = "@mainstaytv"

# Real frames from the cleared research clips (source:path, timestamp, focus).
# Kept in editor order: 01 Gino Luka, 02 MACK., 03 ZIS & The Curator.
TRACKS = [
    {"rank": "01", "title": "Crash Out Like Ye", "artist": "Gino Luka", "key": "gino"},
    {"rank": "02", "title": "Time O’clock", "artist": "MACK.", "key": "mack"},
    {"rank": "03", "title": "Deep In My Heart", "artist": "ZIS & The Curator", "key": "zis"},
]

FRAMES = {
    "gino": {"source": ROOT / "research" / "bSFHXYu2Rnk" / "video.mp4", "at": 36.5, "focus": (0.5, 0.5)},
    "mack": {"source": ROOT / "research" / "31NhhaS12DU" / "video.mp4", "at": 4.5, "focus": (0.5, 0.5)},
    "zis": {"source": ROOT / "research" / "cxVWKLM7QjA" / "video.mp4", "at": 8.0, "focus": (0.5, 0.42)},
}


def draw_triptych(img: Image.Image, y: int, h: int, tile_w: int, gap: int) -> None:
    """Full-bleed three-up filmstrip, left to right in editor order."""
    for i, track in enumerate(TRACKS):
        cfg = FRAMES[track["key"]]
        if not cfg["source"].exists():
            raise SystemExit(f"missing source clip for {track['key']}: {cfg['source']}")
        tile = frame_band(cfg["source"], cfg["at"], f"{WEEK}_{track['key']}", tile_w, h, cfg["focus"])
        img.paste(tile, (i * (tile_w + gap), y))


def draw_top3(draw: ImageDraw.ImageDraw, x: int, baseline: int, size: int) -> None:
    f = font(size, 900)
    draw.text((x, baseline), "TOP", font=f, fill=PAPER, anchor="ls")
    top_w = draw.textlength("TOP", font=f)
    draw.text((x + top_w + round(size * 0.115), baseline), "3", font=f, fill=BLUE, anchor="ls")


def draw_subline(draw: ImageDraw.ImageDraw, x: int, baseline: int, size: int) -> None:
    f = font(size, 700)
    tracked(draw, (x, baseline), SUBLINE, f, MUTED, size * 0.16, baseline=True)


def draw_track_list(draw: ImageDraw.ImageDraw, left: int, right: int, first_baseline: int,
                    pitch: int, title_size: int, artist_size: int, artist_gap: int,
                    rank_size: int, rule_gap: int, title_gap: int) -> None:
    rank_f = font(rank_size, 800)
    artist_f = font(artist_size, 400)
    rank_w = draw.textlength("00", font=rank_f)
    title_x = left + rank_w + title_gap
    for i, track in enumerate(TRACKS):
        by = first_baseline + i * pitch
        draw.text((left, by), track["rank"], font=rank_f, fill=BLUE_SOFT, anchor="ls")
        title_f = fit(draw, track["title"], right - title_x, title_size, title_size - 14)
        draw.text((title_x, by), track["title"], font=title_f, fill=PAPER, anchor="ls")
        draw.text((title_x, by + artist_gap), track["artist"], font=artist_f, fill=BODY, anchor="ls")
        if i < len(TRACKS) - 1:
            ry = by + rule_gap
            draw.line([(left, ry), (right, ry)], fill=RULE, width=2)


def make_youtube() -> Path:
    W, H = 1280, 720
    img = background(W, H)
    lockup(ImageDraw.Draw(img), 56, 34, size=20, square=14, text=LOCKUP_TEXT)
    sw = sticker_width(DISPLAY_WEEK, 20)
    sticker(img, W - 56 - sw, 20, DISPLAY_WEEK, size=20)

    draw_triptych(img, y=92, h=236, tile_w=418, gap=13)

    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 11, H], fill=BLUE)

    draw_top3(draw, 56, 464, 134)
    draw.rectangle([56, 488, 56 + 120, 494], fill=BLUE)
    draw.text((56, 550), CATEGORY, font=font(43, 900), fill=PAPER, anchor="ls")
    draw_subline(draw, 56, 582, 15)
    footer(draw, 56, 654, HANDLE_YT, size=24)

    draw_track_list(draw, 620, 1224, first_baseline=404, pitch=108, title_size=48,
                    artist_size=21, artist_gap=31, rank_size=26, rule_gap=55, title_gap=18)

    path = OUT / f"yt-top3-{WEEK}.png"
    img.save(path, "PNG", optimize=True)
    return path


def make_instagram() -> Path:
    W, H = 1080, 1350
    img = background(W, H)
    lockup(ImageDraw.Draw(img), 72, 60, size=22, square=15, text=LOCKUP_TEXT)
    sw = sticker_width(DISPLAY_WEEK, 22)
    sticker(img, W - 72 - sw, 46, DISPLAY_WEEK, size=22)

    draw_triptych(img, y=560, h=200, tile_w=356, gap=6)

    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 14, H], fill=BLUE)

    draw_top3(draw, 72, 372, 272)
    draw.rectangle([72, 402, 72 + 140, 410], fill=BLUE)
    draw.text((72, 472), CATEGORY, font=font(56, 900), fill=PAPER, anchor="ls")
    draw_subline(draw, 72, 506, 18)

    draw_track_list(draw, 72, 1008, first_baseline=824, pitch=138, title_size=56,
                    artist_size=27, artist_gap=40, rank_size=28, rule_gap=68, title_gap=18)
    footer(draw, 72, 1252, HANDLE_IG, size=26)

    path = OUT / f"ig-top3-{WEEK}.png"
    img.save(path, "PNG", optimize=True)
    return path


def make_tiktok() -> Path:
    W, H = 1080, 1920
    img = background(W, H)
    lockup(ImageDraw.Draw(img), 72, 138, size=24, square=16, text=LOCKUP_TEXT)
    sw = sticker_width(DISPLAY_WEEK, 24)
    sticker(img, W - 72 - sw, 122, DISPLAY_WEEK, size=24)

    draw_triptych(img, y=664, h=200, tile_w=356, gap=6)

    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 15, H], fill=BLUE)

    draw_top3(draw, 72, 446, 292)
    draw.rectangle([72, 480, 72 + 160, 489], fill=BLUE)
    draw.text((72, 564), CATEGORY, font=font(66, 900), fill=PAPER, anchor="ls")
    draw_subline(draw, 72, 602, 20)

    draw_track_list(draw, 72, 1008, first_baseline=940, pitch=200, title_size=68,
                    artist_size=32, artist_gap=48, rank_size=30, rule_gap=84, title_gap=22)
    footer(draw, 72, 1536, HANDLE_TIKTOK, size=28)

    path = OUT / f"tiktok-top3-{WEEK}.png"
    img.save(path, "PNG", optimize=True)
    return path


def make_whatsapp() -> Path:
    W, H = 1080, 1080
    img = background(W, H)
    lockup(ImageDraw.Draw(img), 64, 42, size=19, square=12, text=LOCKUP_TEXT)
    sw = sticker_width(DISPLAY_WEEK, 20)
    sticker(img, W - 64 - sw, 30, DISPLAY_WEEK, size=20)

    draw_triptych(img, y=312, h=200, tile_w=356, gap=6)

    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 13, H], fill=BLUE)

    draw_top3(draw, 64, 186, 140)
    draw.rectangle([64, 204, 64 + 104, 211], fill=BLUE)
    draw.text((64, 256), CATEGORY, font=font(40, 900), fill=PAPER, anchor="ls")
    draw_subline(draw, 64, 280, 14)

    draw_track_list(draw, 64, 1016, first_baseline=582, pitch=124, title_size=44,
                    artist_size=22, artist_gap=32, rank_size=22, rule_gap=56, title_gap=16)
    footer(draw, 64, 1000, HANDLE_WA, size=23)

    path = OUT / f"whatsapp-top3-{WEEK}.png"
    img.save(path, "PNG", optimize=True)
    return path


RENDERERS = {
    "youtube": make_youtube,
    "instagram": make_instagram,
    "tiktok": make_tiktok,
    "whatsapp": make_whatsapp,
}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", choices=sorted(RENDERERS), help="render one surface")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    names = [args.only] if args.only else list(RENDERERS)
    for name in names:
        path = RENDERERS[name]()
        with Image.open(path) as im:
            print(f"saved {path.relative_to(ROOT)} ({im.size[0]}x{im.size[1]})")


if __name__ == "__main__":
    main()
