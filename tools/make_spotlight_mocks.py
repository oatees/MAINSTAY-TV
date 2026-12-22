"""Generate lime-on-ink mock cards for the artist-spotlight surface only.

Reuses the real spotlight renderers (render_spotlight.py for vertical,
render_spotlight_youtube.py for YouTube) with the Blue on Ink palette swapped
for the lime palette sampled from design/mockups/accent-lime-ink.png, so the
mocks preview the actual spotlight layout rather than a redrawn one.

This is an exploration for the artist-spotlight surface only: it does not touch
DESIGN.md or the shipped spotlight videos.

Run: python tools/make_spotlight_mocks.py
Out: design/mockups/spotlight-lime-*.png
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SPOT = ROOT / "Content-data" / "ara-africa" / "spotlight" / "ARA-SPOTLIGHT-002"
OUT = ROOT / "design" / "mockups"

sys.path.insert(0, str(SPOT))
import render_spotlight as V  # noqa: E402
import render_spotlight_youtube as Y  # noqa: E402

# Lime on ink, sampled from accent-lime-ink.png
LIME = {
    "INK": (13, 15, 12),
    "BLUE": (198, 255, 58),
    "SOFT": (214, 255, 130),
    "PAPER": (246, 248, 240),
    "BODY": (196, 204, 186),
    "MUTED": (130, 142, 120),
    "RULE": (38, 46, 32),
}


def tmpdir() -> str:
    prefer = r"C:\Users\otsil\AppData\Local\Temp\opencode"
    parent = prefer if os.path.isdir(prefer) else None
    return tempfile.mkdtemp(prefix="spotlight-mocks-", dir=parent)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, value in LIME.items():
        setattr(V, name, value)
    # draw_words binds paper/blue as default args at import time - repoint them
    V.draw_words.__defaults__ = (V.PAPER, V.BLUE)

    build = tmpdir()
    try:
        # vertical
        V.BUILD = os.path.join(build, "vertical")
        os.makedirs(V.BUILD, exist_ok=True)
        bases = V.build_base_chromes()
        cards = V.build_cards()

        base = Image.open(bases["kalahari"]).convert("RGBA")
        text = "THERE'S A {TV} STANDING IN THE MIDDLE OF A KALAHARI FIELD."
        lay = V.layout_caption(text)
        cap = Image.open(V.draw_caption_png(0, text, lay)).convert("RGBA")
        base.alpha_composite(cap, (0, V.CAP_ZONE_Y))
        base.convert("RGB").save(OUT / "spotlight-lime-1080x1920.png")

        Image.open(cards["card01"]).save(OUT / "spotlight-lime-card-1080x1920.png")
        Image.open(cards["end"]).save(OUT / "spotlight-lime-end-1080x1920.png")

        # youtube / horizontal
        Y.BUILD = os.path.join(build, "horizontal")
        os.makedirs(Y.BUILD, exist_ok=True)
        bases_y = Y.build_chromes_yt()
        cards_y = Y.build_cards_yt()

        base_y = Image.open(bases_y["kalahari"]).convert("RGBA")
        text_y = "SO WHY CAN'T YOU {LOOK AWAY}?"
        lay_y = Y.layout_caption_yt(text_y)
        cap_y = Image.open(Y.draw_caption_png_yt(0, lay_y)).convert("RGBA")
        base_y.alpha_composite(cap_y, (Y.COL_X, Y.CAP_PNG_TOP))
        base_y.convert("RGB").save(OUT / "spotlight-lime-1920x1080.png")

        Image.open(cards_y["end"]).save(OUT / "spotlight-lime-end-1920x1080.png")
    finally:
        shutil.rmtree(build, ignore_errors=True)

    for p in sorted(OUT.glob("spotlight-lime-*.png")):
        print(f"{p.relative_to(ROOT)}  {p.stat().st_size} bytes")


if __name__ == "__main__":
    main()
