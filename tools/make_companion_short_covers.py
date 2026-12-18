"""Render the W51 companion-short cover cards (1080x1920).

Each cover pairs one real frame from that short's source video with a
Blue on Ink poster lockup, rotated week sticker, paired poster lines, blue
rule, handle footer and ghost TV. Real frames only; no generated art.

Run:
    python tools/make_companion_short_covers.py
    python tools/make_companion_short_covers.py --only oclock

Outputs in brand/graphics/:
    short-cover-crash-out-like-ye-2026-W51.png   Gino Luka
    short-cover-time-oclock-2026-W51.png         MACK.
    short-cover-deep-in-my-heart-2026-W51.png    ZIS & The Curator
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from blue_ink_graphics import (
    BLUE, BLUE_SOFT, INK, MUTED, PAPER, ROOT, RULE,
    background, cover_crop, extract_frame, fit_tracked, font, footer, lockup,
    sticker, sticker_width, tracked, tracked_width,
)

OUT = ROOT / "brand" / "graphics"
W, H = 1080, 1920
LEFT = 72
MAX_W = W - LEFT * 2  # 936

FRAME_Y = 352
FRAME_H = 608
RULE_Y = 1480
FOOTER_Y = 1546

HANDLES = "@mainstaytv · @mainstaytv267"
LOCKUP_TEXT = "MAINSTAY · VISUAL RULE"
STICKER_TEXT = "WEEK 51"
SIGN_OFF = "NEW MUSIC, WITH CONTEXT."

COVERS = [
    {
        "slug": "crash-out-like-ye",
        "out": "short-cover-crash-out-like-ye-2026-W51.png",
        "source": "research/bSFHXYu2Rnk/video.mp4",
        "at": 36.5,
        "focus": (0.5, 0.5),
        "artist": "GINO LUKA",
        "track": "CRASH OUT LIKE YE",
        "hook": [("THE HALLWAY", PAPER), ("KEEPS", BLUE), ("RETURNING", BLUE)],
    },
    {
        "slug": "time-oclock",
        "out": "short-cover-time-oclock-2026-W51.png",
        "source": "research/31NhhaS12DU/video.mp4",
        "at": 4.5,
        "focus": (0.5, 0.5),
        "artist": "MACK.",
        "track": "TIME O’CLOCK",
        "hook": [("THE FRAME STAYS", PAPER), ("THE WORDS MOVE", BLUE)],
    },
    {
        "slug": "deep-in-my-heart",
        "out": "short-cover-deep-in-my-heart-2026-W51.png",
        "source": "research/cxVWKLM7QjA/video.mp4",
        "at": 8.0,
        "focus": (0.5, 0.42),
        "artist": "ZIS & THE CURATOR",
        "track": "DEEP IN MY HEART",
        "hook": [("ONE CITY", PAPER), ("ONE BREAK", BLUE)],
    },
]


def ghost_tv(draw: ImageDraw.ImageDraw) -> None:
    """Oversized Rule-colour TV low on the right; texture only."""
    gf = font(440, 900)
    bbox = draw.textbbox((0, 0), "TV", font=gf)
    x = W - 26 - (bbox[2] - bbox[0])
    y = 1652 - bbox[1]
    draw.text((x, y), "TV", font=gf, fill=RULE)


def render_cover(card: dict) -> Path:
    img = background(W, H)
    draw = ImageDraw.Draw(img)
    ghost_tv(draw)

    # Real frame, full-bleed 16:9 band on the ink field.
    source = ROOT / card["source"]
    if not source.exists():
        raise SystemExit(f"missing source clip: {source}")
    frame = cover_crop(extract_frame(source, card["at"], card["slug"]), W, FRAME_H, card["focus"])
    img.paste(frame, (0, FRAME_Y))

    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 14, H], fill=BLUE)

    # Masthead row: lockup left, week sticker right.
    lockup(draw, LEFT, 78, size=22, square=18, text=LOCKUP_TEXT)
    sw = sticker_width(STICKER_TEXT, 24)
    sticker(img, W - LEFT - sw, 56, STICKER_TEXT, size=24)
    draw = ImageDraw.Draw(img)

    # Artist and track above the frame.
    artist_f = fit_tracked(draw, [card["artist"]], MAX_W, start=88, weight=900, tracking_em=-0.02)
    draw.text((LEFT, 254), card["artist"], font=artist_f, fill=PAPER, anchor="ls")
    track_label = f"“{card['track']}”"
    tracked(draw, (LEFT, 290), track_label, font(24, 700), BLUE_SOFT, 24 * 0.16)

    # Paired poster lines, centred between frame and rule.
    lines = [text for text, _ in card["hook"]]
    hook_f = fit_tracked(draw, lines, MAX_W, start=172, weight=900, tracking_em=-0.03)
    size = hook_f.size
    tracking = -0.03 * size
    lead = round(size * 0.95)
    cap_h = hook_f.getbbox("H")[3] - hook_f.getbbox("H")[1]
    block_h = cap_h + (len(lines) - 1) * lead
    center = (FRAME_Y + FRAME_H + RULE_Y) / 2
    first_baseline = center - block_h / 2 + cap_h
    for i, (text, fill) in enumerate(card["hook"]):
        tracked(draw, (LEFT, first_baseline + i * lead), text, hook_f, fill, tracking, baseline=True)

    # Blue rule and footer.
    draw.rectangle([LEFT, RULE_Y, LEFT + 136, RULE_Y + 8], fill=BLUE)
    footer(draw, LEFT, FOOTER_Y, HANDLES, size=26)

    sign_f = font(15, 700)
    sign_tracking = 2.4
    sign_w = tracked_width(SIGN_OFF, sign_f, sign_tracking)
    tracked(draw, (W - LEFT - sign_w, FOOTER_Y + 8), SIGN_OFF, sign_f, MUTED, sign_tracking)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / card["out"]
    img.save(path, "PNG", optimize=True)
    return path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--only", help="slug substring to render")
    args = ap.parse_args()
    rendered = 0
    for card in COVERS:
        if args.only and args.only not in card["slug"]:
            continue
        path = render_cover(card)
        rendered += 1
        print(f"saved {path.relative_to(ROOT)} ({W}x{H})")
    if not rendered:
        raise SystemExit(f"no cover matched --only {args.only!r}")


if __name__ == "__main__":
    main()
