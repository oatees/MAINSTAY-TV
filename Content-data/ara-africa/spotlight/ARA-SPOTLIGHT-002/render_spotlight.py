"""Render the ARA AFRICA artist-spotlight 002 video (3 Songs, 3 Worlds).

Vertical 1080x1920, 30 fps, H.264/AAC, 3:43.5 (223.5 s). Local files only:
real footage/audio from Content-data/ara-africa/research/, Blue on Ink system
from DESIGN.md, Archivo from design/spotlights/ara-africa/assets/fonts/.

Stages (run from the repo root or anywhere):
  python render_spotlight.py assets   # chrome bases, chapter/end cards, caption PNGs, schedule
  python render_spotlight.py audio    # exact 223.5 s audio bed (3 songs, loudness-matched)
  python render_spotlight.py video    # per-segment H.264 render + concat (mute)
  python render_spotlight.py mux      # mux video + audio into the final MP4
  python render_spotlight.py all

Everything is built under ./build/ (intermediate) and the final MP4 sits next
to this script. The edit timeline and caption cards are the locked plan from
script.md + tmp-verify/surface-brief.md.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
HERE = os.path.join(ROOT, "Content-data", "ara-africa", "spotlight", "ARA-SPOTLIGHT-002")
RES = os.path.join(ROOT, "Content-data", "ara-africa", "research")
BUILD = os.path.join(HERE, "build")
FONTS_DIR = os.path.join(ROOT, "design", "spotlights", "ara-africa", "assets", "fonts")

FFMPEG = (
    r"C:\Users\otsil\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
)
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")

OUT_NAME = "ara-africa-spotlight-3-songs-3-worlds-1080x1920.mp4"
OUT_PATH = os.path.join(HERE, OUT_NAME)

SOURCES = {
    "K": {"id": "hAtj86ln-YY", "gain_db": -6.0},
    "M": {"id": "MpjVgZt7EvU", "gain_db": 0.0},
    "B": {"id": "8PCruxdKVbw", "gain_db": 1.8},
}

W, H = 1080, 1920
FPS = 30
TOTAL = 223.5
TOTAL_FRAMES = int(round(TOTAL * FPS))  # 6705

# Blue on Ink tokens (DESIGN.md)
INK = (11, 18, 32)
BLUE = (59, 140, 255)
SOFT = (156, 196, 255)
PAPER = (246, 248, 252)
BODY = (199, 211, 230)
MUTED = (131, 149, 176)
RULE = (34, 49, 74)

BAND_Y = 330
BAND_H = 608
CAP_ZONE_Y = 950
CAP_ZONE_H = 320
CAP_ZONE_BOTTOM = CAP_ZONE_Y + CAP_ZONE_H
CAP_BAR_X = 72
CAP_BAR_W = 8
CAP_X = 104
CAP_W = 836
CAP_TOP = 966
CAP_MAX_BOTTOM = 1244

FONT_FILES = {
    400: os.path.join(FONTS_DIR, "Archivo-400.ttf"),
    700: os.path.join(FONTS_DIR, "Archivo-700.ttf"),
    900: os.path.join(FONTS_DIR, "Archivo-900.ttf"),
}


# --------------------------------------------------------------------------
# Fonts & text helpers
# --------------------------------------------------------------------------

@lru_cache(maxsize=None)
def font(weight: int, size: int):
    return ImageFont.truetype(FONT_FILES[weight], size)


def tracked_w(text: str, fnt, tracking_px: float) -> float:
    if not text:
        return 0.0
    return sum(fnt.getlength(ch) for ch in text) + tracking_px * (len(text) - 1)


def draw_tracked(draw: ImageDraw.ImageDraw, x: float, baseline: float, text: str,
                 fnt, fill, tracking_px: float = 0.0) -> float:
    for ch in text:
        draw.text((x, baseline), ch, font=fnt, fill=fill, anchor="ls")
        x += fnt.getlength(ch) + tracking_px
    return x


def cap_h(fnt) -> int:
    return -int(fnt.getbbox("H", anchor="ls")[1])


def clean(text: str) -> str:
    for bad, good in [
        ("\u2019", "'"), ("\u2018", "'"), ("\u201c", '"'), ("\u201d", '"'),
        ("\u2013", "-"), ("\u2026", "..."), ("\u00a0", " "),
    ]:
        text = text.replace(bad, good)
    return text


def parse_spans(text: str) -> list[tuple[str, bool]]:
    """Split caption text into (word, is_blue) tokens, dropping braces."""
    words: list[tuple[str, bool]] = []
    buf = ""
    in_blue = False
    blue = False
    for ch in text:
        if ch == "{":
            in_blue = True
            blue = True
            continue
        if ch == "}":
            in_blue = False
            continue
        if ch == " ":
            if buf:
                words.append((buf, blue))
                buf = ""
                blue = in_blue
            continue
        if in_blue:
            blue = True
        buf += ch
    if buf:
        words.append((buf, blue))
    return words


CAP_WORD_EXTRA_EM = 0.10  # extra word gap so 88px caps don't crowd


def token_adv(word: str, fnt, tracking_px: float) -> float:
    return fnt.getlength(word) + tracking_px * len(word)


def word_space(fnt, tracking_px: float) -> float:
    return fnt.getlength(" ") + tracking_px + fnt.size * CAP_WORD_EXTRA_EM


def line_adv(words: list[tuple[str, bool]], fnt, tracking_px: float) -> float:
    if not words:
        return 0.0
    space_adv = word_space(fnt, tracking_px)
    return sum(token_adv(w, fnt, tracking_px) for w, _ in words) + space_adv * (len(words) - 1) - tracking_px


def draw_words(draw, x: float, baseline: float, words: list[tuple[str, bool]], fnt,
               tracking_px: float, paper=PAPER, blue=BLUE) -> float:
    space_adv = word_space(fnt, tracking_px)
    for i, (w, is_blue) in enumerate(words):
        if i:
            x += space_adv
        draw.text((x, baseline), w, font=fnt, fill=blue if is_blue else paper, anchor="ls")
        x += token_adv(w, fnt, tracking_px)
    return x - tracking_px


# Scoped exception recorded in DESIGN.md: Artist Spotlight uses lime on ink.
LIME = {
    "INK": (13, 15, 12),
    "BLUE": (198, 255, 58),
    "SOFT": (214, 255, 130),
    "PAPER": (246, 248, 240),
    "BODY": (196, 204, 186),
    "MUTED": (130, 142, 120),
    "RULE": (38, 46, 32),
}


def apply_palette(name: str) -> None:
    """Swap the accent palette at runtime (default blue; lime for Artist Spotlight)."""
    if name != "lime":
        return
    g = globals()
    for key, value in LIME.items():
        g[key] = value
    # draw_words binds paper/blue as default args at import time - repoint them
    draw_words.__defaults__ = (g["PAPER"], g["BLUE"])


def wrap_balanced(words: list[tuple[str, bool]], fnt, max_w: float, tracking_px: float,
                  max_lines: int = 3):
    """Return the fewest-line balanced wrap (list of word-lists) or None."""
    n = len(words)
    if n == 0:
        return None
    widths = [[0.0] * (n + 1) for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n + 1):
            widths[i][j] = line_adv(words[i:j], fnt, tracking_px)
    for k in range(1, max_lines + 1):
        if k > n:
            break
        # dp[l][i] = (cost, prev_i) for first i words in l lines
        INF = float("inf")
        dp = [[(INF, -1)] * (n + 1) for _ in range(k + 1)]
        dp[0][0] = (0.0, -1)
        for l in range(1, k + 1):
            for i in range(1, n + 1):
                best = (INF, -1)
                for p in range(l - 1, i):
                    if dp[l - 1][p][0] == INF:
                        continue
                    w = widths[p][i]
                    if w > max_w:
                        continue
                    cost = dp[l - 1][p][0] + (max_w - w) ** 2
                    if cost < best[0]:
                        best = (cost, p)
                dp[l][i] = best
        if dp[k][n][0] < INF:
            lines = []
            i = n
            for l in range(k, 0, -1):
                p = dp[l][i][1]
                lines.append(words[p:i])
                i = p
            return list(reversed(lines))
    return None


# --------------------------------------------------------------------------
# Base field, chrome, cards
# --------------------------------------------------------------------------

def make_base(with_edge_bar: bool = False) -> Image.Image:
    """Ink ground + soft accent-blue wash (peak 12.5%) from the upper right."""
    gw, gh = 54, 96
    xs = np.linspace(0.0, 1.0, gw, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, gh, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    # t=1 at the top-right corner, falls off smoothly toward the left/bottom
    t = np.clip(0.72 * xx + 0.28 * (1.0 - yy), 0.0, 1.0)
    alpha = (t ** 2.2 * 0.125)
    base = np.zeros((gh, gw, 3), dtype=np.float32)
    for c in range(3):
        base[:, :, c] = INK[c] + (BLUE[c] - INK[c]) * alpha
    small = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
    img = small.resize((W, H), Image.BICUBIC)
    if with_edge_bar:
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 13, H - 1], fill=BLUE)
    return img


def make_edgebar() -> Image.Image:
    im = Image.new("RGBA", (14, H), BLUE + (255,))
    return im


def make_sticker(label: str, size: int = 27) -> Image.Image:
    f = font(900, size)
    track = 0.07 * size
    tw = tracked_w(label, f, track)
    ch = cap_h(f)
    pad_x, pad_y = 24, 15
    w = int(math.ceil(tw + 2 * pad_x))
    h = int(math.ceil(ch + 2 * pad_y + size * 0.10))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=BLUE + (255,))
    draw_tracked(d, pad_x, pad_y + ch, label, f, INK, track)
    return im.rotate(4, resample=Image.BICUBIC, expand=True)


CHAPTERS = {
    "intro": ("ARTIST SPOTLIGHT · 3 SONGS · 3 WORLDS", [("ARA ", False), ("AFRICA", True)]),
    "kalahari": ("FIRST WORLD · ARTIST SPOTLIGHT", [("01 ", True), ("KALAHARI FREESTYLE", False)]),
    "mosetsana": ("SECOND WORLD · ARTIST SPOTLIGHT", [("02 ", True), ("MOSETSANA", False)]),
    "badimo": ("THIRD WORLD · ARTIST SPOTLIGHT", [("03 ", True), ("BADIMO BA MPITSA", False)]),
    "verdict": ("ARA AFRICA · ARTIST SPOTLIGHT", [("PRESS ONE ", False), ("FIRST", True)]),
}


def draw_chrome_core(img: Image.Image, sticker_label: str = "SPOTLIGHT 002") -> None:
    """Header lockup + rotated sticker + ticker strip + footer + ghost TV."""
    d = ImageDraw.Draw(img)
    # header lockup
    d.rectangle([72, 76, 99, 103], fill=BLUE)
    f_lock = font(700, 32)
    draw_tracked(d, 118, 102, "MAINSTAY TV", f_lock, SOFT, 0.14 * 32)
    # sticker
    st = make_sticker(sticker_label)
    cx, cy = 858, 90
    img.paste(st, (int(cx - st.width / 2), int(cy - st.height / 2)), st)
    # ticker strip
    d.rectangle([0, 140, W - 1, 195], fill=BLUE)
    ticker = "NEW MUSIC, WITH CONTEXT · HERE TO STAY"
    f_tick = font(900, 28)
    tr = 0.10 * 28
    tw = tracked_w(ticker, f_tick, tr)
    draw_tracked(d, (W - tw) / 2, 178, ticker, f_tick, INK, tr)
    # ghost TV
    f_ghost = font(900, 340)
    d.text((1016, 1528), "TV", font=f_ghost, fill=RULE, anchor="rs")
    # footer
    d.rectangle([72, 1548, 1007, 1549], fill=RULE)
    d.rectangle([72, 1570, 91, 1589], fill=BLUE)
    draw_tracked(d, 104, 1589, "@mainstaytv267", font(700, 28), SOFT, 0.10 * 28)
    f_meta = font(700, 22)
    meta = "SPOTLIGHT 002"
    trm = 0.16 * 22
    wm = tracked_w(meta, f_meta, trm)
    draw_tracked(d, 1008 - wm, 1588, meta, f_meta, MUTED, trm)


def build_base_chromes(keep: bool = True) -> dict[str, str]:
    paths = {}
    for variant, (label, title_spans) in CHAPTERS.items():
        img = make_base()
        draw_chrome_core(img)
        d = ImageDraw.Draw(img)
        # chapter row
        d.rectangle([72, 222, 203, 229], fill=BLUE)
        draw_tracked(d, 72, 258, label, font(700, 22), SOFT, 0.16 * 22)
        f_title = font(900, 46)
        tr = -0.02 * 46
        x = 72
        for text, is_blue in title_spans:
            draw_tracked(d, x, 310, text, f_title, BLUE if is_blue else PAPER, tr)
            x += tracked_w(text, f_title, tr)
            if text.endswith(" "):
                x += 0.12 * 46  # keep the rank / artist words from crowding
        p = os.path.join(BUILD, f"base_{variant}.png")
        img.save(p)
        paths[variant] = p
    return paths


def fit_display_size(lines: list[str], weight: int, max_w: float, max_size: int,
                     tracking_em: float = -0.04, min_size: int = 60) -> int:
    for size in range(max_size, min_size - 1, -1):
        f = font(weight, size)
        tr = tracking_em * size
        if all(tracked_w(line, f, tr) <= max_w for line in lines):
            return size
    return min_size


def build_cards() -> dict[str, str]:
    paths = {}
    # chapter cards
    cards = [
        ("card01", "FIRST WORLD", "01", ["KALAHARI", "FREESTYLE"], "THE FIELD"),
        ("card02", "SECOND WORLD", "02", ["MOSETSANA"], "GOLD, THEN BLUE"),
        ("card03", "THIRD WORLD", "03", ["BADIMO BA", "MPITSA"], "THE MIC"),
    ]
    for name, label, num, title_lines, descriptor in cards:
        img = make_base(with_edge_bar=True)
        draw_chrome_core(img)
        d = ImageDraw.Draw(img)
        draw_tracked(d, 72, 386, label, font(700, 30), SOFT, 0.18 * 30)
        # giant number
        f_num = font(900, 350)
        trn = -0.045 * 350
        draw_tracked(d, 62, 742, num, f_num, BLUE, trn)
        # blue rule
        d.rectangle([72, 792, 291, 802], fill=BLUE)
        # title block (cap at 150 so two-line titles keep air above the descriptor)
        size = fit_display_size(title_lines, 900, 936, 150)
        f_t = font(900, size)
        trt = -0.035 * size
        lead = int(round(size * 0.90))
        baseline = 802 + 96 + cap_h(f_t)
        for i, line in enumerate(title_lines):
            draw_tracked(d, 68, baseline + i * lead, line, f_t, PAPER, trt)
        ty = baseline + (len(title_lines) - 1) * lead
        # descriptor
        draw_tracked(d, 72, 1192, descriptor, font(700, 28), BODY, 0.16 * 28)
        p = os.path.join(BUILD, f"{name}.png")
        img.save(p)
        paths[name] = p

    # end card
    img = make_base(with_edge_bar=True)
    draw_chrome_core(img, sticker_label="HERE TO STAY")
    d = ImageDraw.Draw(img)
    draw_tracked(d, 72, 268, "ARTIST SPOTLIGHT · ARA AFRICA", font(700, 24), SOFT, 0.16 * 24)

    hero_lines = ["3 SONGS.", "3 WORLDS."]
    hsize = fit_display_size(hero_lines, 900, 936, 190, -0.04)
    fh = font(900, hsize)
    trh = -0.04 * hsize
    hlead = int(round(hsize * 0.90))
    base_y = 300 + cap_h(fh)
    draw_tracked(d, 64, base_y, hero_lines[0], fh, PAPER, trh)
    draw_tracked(d, 64, base_y + hlead, hero_lines[1], fh, BLUE, trh)
    hero_bottom = base_y + hlead
    d.rectangle([72, hero_bottom + 54, 291, hero_bottom + 64], fill=BLUE)

    # ranked list (editor order, not a chart)
    list_top = hero_bottom + 122
    row_h = 66
    rows = [("01", "KALAHARI FREESTYLE"), ("02", "MOSETSANA"), ("03", "BADIMO BA MPITSA")]
    f_row = font(900, 46)
    d.rectangle([72, list_top, 1007, list_top + 1], fill=RULE)
    for i, (rank, title) in enumerate(rows):
        y0 = list_top + i * row_h
        base = y0 + 20 + cap_h(f_row)
        draw_tracked(d, 72, base, rank, f_row, SOFT, -0.02 * 46)
        draw_tracked(d, 196, base, title, f_row, PAPER, -0.02 * 46)
        d.rectangle([72, y0 + row_h, 1007, y0 + row_h + 1], fill=RULE)
    list_bottom = list_top + 3 * row_h

    # tagline
    tag_top = list_bottom + 72
    tsize = fit_display_size(["ONE ARTIST WHO'S", "HERE TO STAY."], 900, 936, 72, -0.03)
    ft = font(900, tsize)
    tlead = int(round(tsize * 0.98))
    tbase = tag_top + cap_h(ft)
    draw_tracked(d, 72, tbase, "ONE ARTIST WHO'S", ft, PAPER, -0.03 * tsize)
    draw_tracked(d, 72, tbase + tlead, "HERE TO STAY.", ft, BLUE, -0.03 * tsize)

    # outro lockup
    out_top = tbase + tlead + 82
    fo = font(900, 68)
    draw_tracked(d, 68, out_top + cap_h(fo), "MAINSTAY.", fo, PAPER, -0.03 * 68)
    out2 = out_top + cap_h(fo) + 48
    draw_tracked(d, 72, out2, "NEW MUSIC, WITH CONTEXT.", font(700, 27), SOFT, 0.16 * 27)

    p = os.path.join(BUILD, "end.png")
    img.save(p)
    paths["end"] = p
    return paths


# --------------------------------------------------------------------------
# Caption cards & schedule
# --------------------------------------------------------------------------

# (t0, t1, [(caption text with {blue spans}, optional weight)])
CAPTION_BEATS = [
    (0, 5, [
        ("THERE'S A {TV} STANDING", None),
        ("IN THE MIDDLE OF A KALAHARI FIELD.", None),
    ]),
    (5, 8, [
        ("NO PLUG. NO SIGNAL.", None),
        ("{NOBODY WATCHING}.", None),
    ]),
    (8, 11, [
        ("SO WHY CAN'T YOU {LOOK AWAY}?", None),
    ]),
    (11, 17, [
        ("ARA {AFRICA}.", None),
        ("THREE SONGS. THREE WORLDS.", None),
        ("BY THE END, YOU'LL KNOW", None),
        ("WHICH ONE TO {PRESS FIRST}.", None),
    ]),
    # 17-20 chapter card 01
    (20, 28, [
        ("A FREESTYLE USUALLY LIVES IN A ROOM", None),
        ("OR ON A {STREET CORNER}.", None),
        ("THIS ONE LIVES IN THE {MIDDLE OF NOWHERE}.", None),
    ]),
    (28, 34, [
        ("NO PLUG. NO SOCKET.", None),
        ("NOT EVEN A NEIGHBOUR CLOSE ENOUGH", None),
        ("TO COMPLAIN ABOUT THE {NOISE}.", None),
    ]),
    (34, 49, [
        ("THE {TV} DOES THE WORK", None),
        ("OF A WHOLE SET.", None),
        ("A MAN IN A {RED BEANIE}", None),
        ("WALKS PAST IT WITH A STICK.", None),
        ("LATER, THE SCREEN CATCHES HIS REFLECTION,", None),
        ("AND THE DRONE PULLS BACK", None),
        ("UNTIL HE'S A DOT", None),
        ("IN THE DRY GRASS.", None),
    ]),
    (49, 56, [
        ("IT LOOKS LIKE A MISTAKE.", None),
        ("IT ISN'T.", None),
        ("ONE PROP, ONE LANDSCAPE, ONE LINE: {THIS IS DO OR DIE.}", None),
    ]),
    (56, 64, [
        ("NO STUDIO WALLS.", None),
        ("NO WHITE BACKDROP.", None),
        ("JUST DIRT, SKY, AND A SCREEN", None),
        ("REFLECTING THE {ARTIST} BACK.", None),
    ]),
    (64, 71, [
        ("SO WOULD YOU WALK PAST A {TV}", None),
        ("IN THE MIDDLE OF NOWHERE,", None),
        ("OR STOP AND CHECK {WHAT'S ON}?", None),
    ]),
    (71, 76, [
        ("THAT'S {KALAHARI FREESTYLE} —", None),
        ("NO ROOM NEEDED. JUST A SCENE.", None),
    ]),
    (76, 82, [
        ("BUT A TV IN A FIELD", None),
        ("IS ONLY ONE WORLD.", None),
        ("NEXT, THE {LIGHT CHANGES}.", None),
    ]),
    # 82-85 chapter card 02
    (85, 92, [
        ("THIS ONE STARTS IN {GOLD}.", None),
        ("GOLDEN-HOUR TREES, A YELLOW TITLE,", None),
        ("A MAN WALKING DOWN", None),
        ("A DIRT ROAD.", None),
    ]),
    (92, 96, [
        ("THEN HE STEPS OUT,", None),
        ("AND THE WHOLE PICTURE TURNS {COLD BLUE}.", None),
    ]),
    (96, 100, [
        ("SAME PLACE. SAME ROAD. SAME ARTIST.", None),
        ("THE TEMPERATURE JUST {DROPS}.", None),
    ]),
    (100, 108, [
        ("NO NEW LOCATION.", None),
        ("NO NEW OUTFIT.", None),
        ("THE GRADE DOES THE {ACTING},", None),
        ("AND IT DOESN'T EVEN ASK FOR A RAISE.", None),
    ]),
    (108, 117, [
        ("YOU EVER WATCH A VIDEO", None),
        ("CHANGE MOOD WITHOUT CHANGING THE SCENERY?", None),
        ("THE {GOLD} FEELS LIKE A MEMORY.", None),
        ("THE {BLUE} FEELS LIKE THE NIGHT.", None),
    ]),
    (117, 124, [
        ("WIDE ROAD. DARK TREES.", None),
        ("A SLOW WALK.", None),
        ("THEN A {WARM CLOSE-UP}", None),
        ("AS THE SUN DROPS BEHIND THE TREES.", None),
    ]),
    (124, 129, [
        ("WHICH MOOD WOULD YOU", None),
        ("PRESS PLAY ON:", None),
        ("THE {GOLD},", None),
        ("OR THE {BLUE}?", None),
    ]),
    (129, 134, [
        ("THAT'S {MOSETSANA} —", None),
        ("WARM, COLD, AND WARM AGAIN", None),
        ("BEFORE THE SONG LETS GO.", None),
    ]),
    (134, 139, [
        ("TWO WORLDS DOWN.", None),
        ("THE THIRD ONE DROPS THE {COLOUR} COMPLETELY.", None),
    ]),
    # 139-142 chapter card 03
    (142, 146, [
        ("BLACK AND {WHITE}.", None),
        ("NO TITLE CARD.", None),
        ("NO SLOW INTRO.", None),
    ]),
    (146, 153, [
        ("A MAN IN A {BUCKET HAT}", None),
        ("AND SHADES", None),
        ("WALKS DOWN A DIRT PATH", None),
        ("LIKE HE'S ALREADY LATE FOR SOMETHING.", None),
    ]),
    (153, 158, [
        ("THEN THE FRAME GOES DARK,", None),
        ("AND A {VINTAGE MIC}", None),
        ("APPEARS OUT OF THE BLACK.", None),
    ]),
    (158, 165, [
        ("AND HE JUST... {PERFORMS}.", None),
        ("ONE SETUP, ONE SUSTAINED TAKE,", None),
        ("STRAIGHT INTO THE MIC.", None),
        ("NO DANCERS. JUST {PRESSURE}.", None),
    ]),
    (165, 171, [
        ("THE LYRIC BOXES", None),
        ("LAND LIKE {STAMPS}.", None),
        ("BLACK RECTANGLES,", None),
        ("WHITE CAPS, PARTLY SETSWANA, PARTLY ENGLISH.", None),
    ]),
    (171, 179, [
        ("THERE'S A LINE ON SCREEN:", None),
        ("{I PRAY MODIMO GUIDE ME AND HELP ME GROW.}", None),
        ("THAT'S THE WHOLE MOOD", None),
        ("OF THIS ONE.", None),
    ]),
    (179, 185, [
        ("COULD YOU HOLD A ROOM", None),
        ("WITH NOTHING BUT A MIC", None),
        ("AND A {BLACK-AND-WHITE} FRAME?", None),
    ]),
    (185, 190, [
        ("THAT'S {BADIMO BA MPITSA} —", None),
        ("AN INTRO THAT WALKS IN", None),
        ("LIKE IT OWNS THE PLACE.", None),
    ]),
    (190, 194, [
        ("THREE SONGS. THREE WORLDS.", None),
        ("SO WHICH ONE DO YOU {PRESS FIRST}?", None),
    ]),
    (194, 203, [
        ("HERE'S MY ORDER.", None),
        ("PRESS {KALAHARI FREESTYLE} FIRST.", None),
        ("THAT TV TELLS YOU EVERYTHING ABOUT ARA AFRICA:", None),
        ("ONE STRONG IMAGE, NO STUDIO, NO SHORTCUTS.", None),
    ]),
    (203, 210, [
        ("THEN {MOSETSANA} WHEN THE SUN DROPS.", None),
        ("THEN {BADIMO BA MPITSA}", None),
        ("WHEN YOU WANT THE ROOM", None),
        ("TO GO QUIET.", None),
    ]),
    (210, 214, [
        ("THREE SONGS. THREE WORLDS.", None),
        ("ONE ARTIST WHO'S {HERE TO STAY}.", None),
    ]),
    (214, 218, [
        ("AGREE OR DISAGREE?", None),
        ("TELL ME WHICH ONE", None),
        ("YOU'D {PRESS FIRST}.", None),
    ]),
]

CAP_SIZES = (88, 82, 76, 70, 64, 58, 52, 46)
CAP_TRACKING_EM = -0.02
CAP_MIN_DUR = 1.2


def count_words(text: str) -> int:
    return len(text.replace("{", " ").replace("}", " ").split())


def split_beat(t0: float, t1: float, cards: list[tuple[str, float | None]]) -> list[tuple[float, float, str]]:
    weights = [w if w is not None else float(count_words(t)) for t, w in cards]
    n = len(weights)
    W_ = t1 - t0
    durs: list[float | None] = [None] * n
    free = set(range(n))
    remaining = W_
    while True:
        tw = sum(weights[i] for i in free)
        fixed_any = False
        for i in sorted(free):
            if remaining * weights[i] / tw < CAP_MIN_DUR:
                durs[i] = CAP_MIN_DUR
                remaining -= CAP_MIN_DUR
                free.remove(i)
                fixed_any = True
        if not fixed_any:
            break
    if free:
        tw = sum(weights[i] for i in free)
        for i in free:
            durs[i] = remaining * weights[i] / tw
    out = []
    t = t0
    for i, (text, _) in enumerate(cards):
        d = float(durs[i])
        out.append((t, t + d, text))
        t += d
    out[-1] = (out[-1][0], t1, out[-1][2])
    return out


def layout_caption(text: str):
    """Pick size + balanced wrap for one caption card. Returns layout or None."""
    words = parse_spans(text.upper())
    for size in CAP_SIZES:
        fnt = font(900, size)
        tr = CAP_TRACKING_EM * size
        lines = wrap_balanced(words, fnt, CAP_W, tr, max_lines=3)
        if not lines:
            continue
        lead = int(round(size * 1.04))
        ch = cap_h(fnt)
        block_h = (len(lines) - 1) * lead + ch
        if CAP_TOP + block_h <= CAP_MAX_BOTTOM:
            widest = max(line_adv(line, fnt, tr) for line in lines)
            if widest <= CAP_W:
                return {"size": size, "lead": lead, "lines": lines, "cap_h": ch, "block_h": block_h}
    raise RuntimeError(f"caption does not fit: {text}")


def draw_caption_png(idx: int, text: str, layout: dict) -> str:
    img = Image.new("RGBA", (W, CAP_ZONE_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fnt = font(900, layout["size"])
    tr = CAP_TRACKING_EM * layout["size"]
    top = CAP_TOP - CAP_ZONE_Y + 4
    baseline = top + layout["cap_h"]
    bar_top = top + 2
    bar_bottom = baseline + (len(layout["lines"]) - 1) * layout["lead"] + 5
    d.rectangle([CAP_BAR_X, bar_top, CAP_BAR_X + CAP_BAR_W - 1, bar_bottom], fill=BLUE + (255,))
    for i, line in enumerate(layout["lines"]):
        draw_words(d, CAP_X, baseline + i * layout["lead"], line, fnt, tr)
    p = os.path.join(BUILD, f"cap_{idx:03d}.png")
    img.save(p)
    return p


def build_captions() -> list[dict]:
    cards: list[dict] = []
    for t0, t1, card_list in CAPTION_BEATS:
        for ct0, ct1, text in split_beat(t0, t1, card_list):
            cards.append({"t0": ct0, "t1": ct1, "text": text})
    for i, c in enumerate(cards):
        lay = layout_caption(c["text"])
        c["index"] = i
        c["size"] = lay["size"]
        c["lines"] = [" ".join(w for w, _ in line) for line in lay["lines"]]
        c["png"] = draw_caption_png(i, c["text"], lay)
    sched = os.path.join(BUILD, "schedule.json")
    with open(sched, "w", encoding="utf-8") as fh:
        json.dump(cards, fh, indent=2, ensure_ascii=False)
    return cards


# --------------------------------------------------------------------------
# Edit timeline (shots + cards)
# --------------------------------------------------------------------------

def S(t0, t1, src, src_start, treatment="wide", chrome="intro", speed=1.0):
    return {"kind": "shot", "t0": t0, "t1": t1, "src": src, "src_start": src_start,
            "treatment": treatment, "chrome": chrome, "speed": speed}


def C(t0, t1, card):
    return {"kind": "card", "t0": t0, "t1": t1, "card": card}


def T(t0, t1, panels, chrome):
    return {"kind": "triptych", "t0": t0, "t1": t1, "panels": panels, "chrome": chrome}


SLOW_START = 146.0
SLOW_DUR = 2.1 / 0.45  # 4.6667 s

SHOTS = [
    # Section 1 - Kalahari Freestyle (0-82)
    S(0, 5, "K", 0.0, chrome="intro"),
    S(5, 8, "K", 76.0, chrome="intro"),
    S(8, 11, "K", 90.0, chrome="intro"),
    S(11, 17, "K", 11.0, chrome="intro"),
    C(17, 20, "card01"),
    S(20, 24.4, "K", 51.0, chrome="kalahari"),
    S(24.4, 28, "K", 24.4, chrome="kalahari"),
    S(28, 29.6, "K", 93.0, chrome="kalahari"),
    S(29.6, 34, "K", 5.6, chrome="kalahari"),
    S(34, 36.9, "K", 18.6, chrome="kalahari"),
    S(36.9, 38.9, "K", 10.0, chrome="kalahari"),
    S(38.9, 40.9, "K", 70.0, chrome="kalahari"),
    S(40.9, 43.1, "K", 76.0, chrome="kalahari"),
    S(43.1, 44.2, "K", 55.4, chrome="kalahari"),
    S(44.2, 46.1, "K", 59.0, chrome="kalahari"),
    S(46.1, 48.2, "K", 22.3, chrome="kalahari"),
    S(48.2, 49, "K", 57.0, chrome="kalahari"),
    S(49, 56, "K", 30.0, chrome="kalahari"),
    S(56, 59, "K", 37.0, chrome="kalahari"),
    S(59, 64, "K", 76.0, chrome="kalahari"),
    S(64, 71, "K", 45.0, chrome="kalahari"),
    S(71, 76, "K", 52.0, chrome="kalahari"),
    S(76, 82, "K", 57.0, chrome="kalahari"),
    # Section 2 - Mosetsana (82-139)
    C(82, 85, "card02"),
    S(85, 92, "M", 6.0, "letterbox", "mosetsana"),
    S(92, 96, "M", 13.0, "letterbox", "mosetsana"),
    S(96, 100, "M", 17.0, "letterbox", "mosetsana"),
    S(100, 108, "M", 21.0, "letterbox", "mosetsana"),
    S(108, 114.65, "M", 29.0, "letterbox", "mosetsana"),
    S(114.65, 117, "M", 45.8, "letterbox", "mosetsana"),  # saturated cold-blue close-up under "THE BLUE FEELS LIKE THE NIGHT."
    S(117, 119.72, "M", 42.35, "letterbox", "mosetsana"),
    S(119.72, 124, "M", 146.0, "letterbox", "mosetsana"),
    S(124, 126.92, "M", 150.28, "letterbox", "mosetsana"),
    S(126.92, 127.92, "M", 140.0, "letterbox", "mosetsana"),
    S(127.92, 129, "M", 153.2, "letterbox", "mosetsana"),
    S(129, 134, "M", 155.28, "letterbox", "mosetsana"),
    S(134, 139, "M", 160.28, "letterbox", "mosetsana"),
    # Section 3 - Badimo Ba Mpitsa (139-223.5)
    C(139, 142, "card03"),
    S(142, 146, "B", 1.5, chrome="badimo"),
    S(SLOW_START, SLOW_START + SLOW_DUR, "B", 5.5, chrome="badimo", speed=0.45),
    S(SLOW_START + SLOW_DUR, 153, "B", 8.0, chrome="badimo"),
    S(153, 158, "B", 10.33, chrome="badimo"),
    S(158, 165, "B", 19.0, chrome="badimo"),
    S(165, 171, "B", 26.0, chrome="badimo"),
    S(171, 179, "B", 73.5, chrome="badimo"),
    S(179, 185, "B", 81.5, chrome="badimo"),
    S(185, 190, "B", 106.0, chrome="badimo"),
    S(190, 190 + 4 / 3, "K", 0.0, chrome="verdict"),
    S(190 + 4 / 3, 190 + 8 / 3, "M", 140.0, "letterbox", "verdict"),
    S(190 + 8 / 3, 194, "B", 5.0, chrome="verdict"),
    S(194, 195.4, "K", 0.0, chrome="verdict"),
    S(195.4, 197.3, "K", 1.8, chrome="verdict"),
    S(197.3, 200.6, "K", 19.7, chrome="verdict"),
    S(200.6, 203, "K", 90.0, chrome="verdict"),
    S(203, 205.33, "M", 155.5, "letterbox", "verdict"),  # sun-low dusk wide under "WHEN THE SUN DROPS."
    S(205.33, 210, "B", 9.0, chrome="verdict"),
    T(210, 214, [("K", 0.5), ("M", 6.0), ("B", 1.5)], "verdict"),
    S(214, 218, "B", 100.0, chrome="verdict"),
    C(218, 223.5, "end"),
]

# Audio bed segments: (source, audio_offset, duration, fade_in, fade_out)
AUDIO_SEGS = [
    ("K", 0.0, 49.0, 0.20, 0.04),
    ("K", 30.0, 33.0, 0.04, 0.15),
    ("M", 3.0, 119.72 - 82.0, 0.15, 0.04),
    ("M", 146.0, 139.0 - 119.72, 0.04, 0.15),
    ("B", 0.0, 32.0, 0.15, 0.04),
    ("B", 73.5, 14.0, 0.04, 0.04),
    ("B", 106.0, 205.33 - 185.0, 0.04, 0.04),
    ("B", 9.0, 214.0 - 205.33, 0.04, 0.04),
    ("B", 100.0, 223.5 - 214.0, 0.04, 2.70),
]


def validate_timeline() -> None:
    # shots cover 0..TOTAL contiguously
    t = 0.0
    for sh in SHOTS:
        assert abs(sh["t0"] - t) < 1e-6, f"timeline gap at {t} -> {sh['t0']}"
        t = sh["t1"]
    assert abs(t - TOTAL) < 1e-6, f"timeline ends at {t}"
    # audio segs cover 0..TOTAL
    acc = 0.0
    for src, off, dur, fi, fo in AUDIO_SEGS:
        acc += dur
    assert abs(acc - TOTAL) < 1e-6, f"audio total {acc}"


# --------------------------------------------------------------------------
# Audio stage
# --------------------------------------------------------------------------

def audio_path(src: str) -> str:
    return os.path.join(RES, SOURCES[src]["id"], "audio.m4a")


def video_path(src: str) -> str:
    return os.path.join(RES, SOURCES[src]["id"], "video.mkv")


def build_audio() -> str:
    out_wav = os.path.join(BUILD, "audio_mix.wav")
    inputs: list[str] = []
    parts: list[str] = []
    labels: list[str] = []
    for i, (src, off, dur, fi, fo) in enumerate(AUDIO_SEGS):
        inputs += ["-ss", f"{off:.4f}", "-t", f"{dur + 0.2:.4f}", "-i", audio_path(src)]
        gain = SOURCES[src]["gain_db"]
        chain = (f"[{i}:a]atrim=0:{dur:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
                 f"volume={gain:.2f}dB")
        if fi > 0:
            chain += f",afade=t=in:st=0:d={fi:.3f}"
        if fo > 0:
            chain += f",afade=t=out:st={dur - fo:.4f}:d={fo:.3f}"
        chain += f"[a{i}]"
        parts.append(chain)
        labels.append(f"[a{i}]")
    fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]"
    cmd = [FFMPEG, "-y", "-v", "error", *inputs, "-filter_complex", fc,
           "-map", "[out]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", out_wav]
    subprocess.run(cmd, check=True)
    probe = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out_wav],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    print(f"audio: {out_wav} ({float(probe):.3f}s)", flush=True)
    return out_wav


# --------------------------------------------------------------------------
# Video stage
# --------------------------------------------------------------------------

def elementary_segments(captions: list[dict]) -> list[dict]:
    """Intersect shots with caption intervals, snap boundaries to frames."""
    bounds = {0.0, TOTAL}
    for sh in SHOTS:
        bounds.add(sh["t0"])
        bounds.add(sh["t1"])
    for c in captions:
        bounds.add(c["t0"])
        bounds.add(c["t1"])
    frame_set = sorted({int(round(b * FPS)) for b in bounds})
    if frame_set[0] != 0 or frame_set[-1] != TOTAL_FRAMES:
        raise RuntimeError(f"frame range {frame_set[0]}..{frame_set[-1]} != 0..{TOTAL_FRAMES}")
    segs = []
    for fa, fb in zip(frame_set, frame_set[1:]):
        if fb <= fa:
            continue
        ta, tb = fa / FPS, fb / FPS
        mid = (ta + tb) / 2.0
        shot = next(sh for sh in SHOTS if sh["t0"] - 1e-9 <= mid <= sh["t1"] + 1e-9)
        cap = None
        if shot["kind"] == "shot":
            cap = next((c for c in captions if c["t0"] - 1e-9 <= mid <= c["t1"] + 1e-9), None)
        segs.append({"fa": fa, "fb": fb, "n": fb - fa, "t0": ta, "t1": tb,
                     "shot": shot, "cap": cap})
    return segs


def encode_segment(idx: int, seg: dict, base_paths: dict, card_paths: dict, edge_path: str) -> str:
    out = os.path.join(BUILD, "segs", f"seg_{idx:04d}.mp4")
    shot = seg["shot"]
    n = seg["n"]
    dur = n / FPS
    common_tail = ["-frames:v", str(n), "-fps_mode", "passthrough",
                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                   "-pix_fmt", "yuv420p", "-an",
                   "-color_primaries", "bt709", "-color_trc", "bt709",
                   "-colorspace", "bt709", "-color_range", "tv", out]

    if shot["kind"] == "card":
        cmd = [FFMPEG, "-y", "-v", "error",
               "-loop", "1", "-framerate", "30", "-t", f"{dur + 0.1:.4f}",
               "-i", card_paths[shot["card"]],
               "-filter_complex",
               "[0:v]fps=30,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p[v]",
               "-map", "[v]", *common_tail]
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        return out

    caption_png = seg["cap"]["png"] if seg["cap"] else None

    if shot["kind"] == "shot":
        src = shot["src"]
        speed = shot["speed"]
        src_off = shot["src_start"] + (seg["t0"] - shot["t0"]) * speed
        src_dur = dur * speed + 0.30
        inputs = ["-loop", "1", "-framerate", "30", "-t", f"{dur + 0.1:.4f}",
                  "-i", base_paths[shot["chrome"]],
                  "-ss", f"{src_off:.4f}", "-t", f"{src_dur:.4f}", "-i", video_path(src)]
        next_idx = 2
        if caption_png:
            inputs += ["-i", caption_png]
            next_idx = 3
        edge_idx = next_idx
        inputs += ["-i", edge_path]
        if shot["treatment"] == "letterbox":
            gscale = ("scale=1080:608:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=bicubic,"
                      "pad=1080:608:(ow-iw)/2:(oh-ih)/2:color=0x0B1220")
        else:
            gscale = ("scale=1080:608:force_original_aspect_ratio=increase:force_divisible_by=2:flags=bicubic,"
                      "crop=1080:608")
        fc = ("[0:v]format=rgb24[bg];"
              f"[1:v]{gscale},setsar=1")
        if speed != 1.0:
            fc += f",setpts=(PTS-STARTPTS)/{speed:.6f},fps=30"
        else:
            # -ss seeks with a sub-frame PTS offset; reset so overlay starts on frame 0
            fc += ",setpts=PTS-STARTPTS"
        fc += ",format=rgb24[f];[bg][f]overlay=0:330:eof_action=pass[o1];"
        cur = "o1"
        if caption_png:
            fc += f"[{cur}][2:v]overlay=0:{CAP_ZONE_Y}:eof_action=repeat[o2];"
            cur = "o2"
        fc += (f"[{cur}][{next_idx}:v]overlay=0:0:eof_action=repeat[o3];"
               "[o3]fps=30,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p[v]")
    else:  # triptych
        panels = shot["panels"]
        inputs = ["-loop", "1", "-framerate", "30", "-t", f"{dur + 0.1:.4f}",
                  "-i", base_paths[shot["chrome"]]]
        for src, pstart in panels:
            off = pstart + (seg["t0"] - shot["t0"])
            inputs += ["-ss", f"{off:.4f}", "-t", f"{dur + 0.30:.4f}", "-i", video_path(src)]
        next_idx = 4
        if caption_png:
            inputs += ["-i", caption_png]
            next_idx = 5
        edge_idx = next_idx
        inputs += ["-i", edge_path]
        fc = ("[0:v]format=rgb24[bg];"
              "[1:v]scale=-2:608:flags=bicubic,crop=360:608,setsar=1,setpts=PTS-STARTPTS,fps=30,format=rgb24[a];"
              "[2:v]scale=-2:608:flags=bicubic,crop=360:608,setsar=1,setpts=PTS-STARTPTS,fps=30,format=rgb24[b];"
              "[3:v]scale=-2:608:flags=bicubic,crop=360:608,setsar=1,setpts=PTS-STARTPTS,fps=30,format=rgb24[c];"
              "[a][b][c]hstack=inputs=3[tri];"
              "[bg][tri]overlay=0:330:eof_action=pass[o1];")
        cur = "o1"
        if caption_png:
            fc += f"[{cur}][4:v]overlay=0:{CAP_ZONE_Y}:eof_action=repeat[o2];"
            cur = "o2"
        fc += (f"[{cur}][{edge_idx}:v]overlay=0:0:eof_action=repeat[o3];"
               "[o3]fps=30,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p[v]")

    cmd = [FFMPEG, "-y", "-v", "error", *inputs, "-filter_complex", fc,
           "-map", "[v]", *common_tail]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"segment {idx} failed:\n{proc.stderr[-1500:]}\nFC: {fc}")
    return out


def build_video(captions: list[dict], base_paths: dict, card_paths: dict,
                limit: int | None = None) -> str:
    segs = elementary_segments(captions)
    seg_dir = os.path.join(BUILD, "segs")
    if os.path.isdir(seg_dir):
        shutil.rmtree(seg_dir)
    os.makedirs(seg_dir)
    edge_path = os.path.join(BUILD, "edgebar.png")
    make_edgebar().save(edge_path)
    paths = []
    todo = segs if limit is None else segs[:limit]
    for i, seg in enumerate(todo):
        p = encode_segment(i, seg, base_paths, card_paths, edge_path)
        paths.append(p)
        if i % 10 == 0 or i == len(todo) - 1:
            print(f"  seg {i + 1}/{len(todo)}  {seg['t0']:7.3f}-{seg['t1']:7.3f}  "
                  f"{seg['shot']['kind']:8s} {seg['shot'].get('src', '')}  cap={seg['cap']['index'] if seg['cap'] else '-'}",
                  flush=True)
    if limit is not None:
        print("limit set; stopping before concat", flush=True)
        return seg_dir
    list_file = os.path.join(BUILD, "segs.txt")
    with open(list_file, "w", encoding="utf-8") as fh:
        for p in paths:
            fh.write("file '" + p.replace("\\", "/") + "'\n")
    silent = os.path.join(BUILD, "video_silent.mp4")
    proc = subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", list_file,
         "-c", "copy", "-movflags", "+faststart", silent],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError("concat failed:\n" + proc.stderr[-1200:])
    info = probe_video(silent)
    print(f"video: {silent}  {info['width']}x{info['height']}  {info['fps']} fps  "
          f"{info['frames']} frames  {info['duration']:.3f}s", flush=True)
    if info["frames"] != TOTAL_FRAMES:
        print(f"WARNING: expected {TOTAL_FRAMES} frames, got {info['frames']}", flush=True)
    meta = {"segments": len(segs), "frames": info["frames"]}
    with open(os.path.join(BUILD, "video_meta.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
    return silent


def probe_video(path: str) -> dict:
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-select_streams", "v:0", "-count_frames",
         "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames,duration",
         "-of", "json", path],
        capture_output=True, text=True, check=True,
    ).stdout
    st = json.loads(out)["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    return {
        "width": int(st["width"]), "height": int(st["height"]),
        "fps": round(float(num) / float(den), 3),
        "frames": int(st["nb_read_frames"]),
        "duration": float(st.get("duration", 0) or 0),
    }


def mux() -> str:
    silent = os.path.join(BUILD, "video_silent.mp4")
    wav = os.path.join(BUILD, "audio_mix.wav")
    for p in (silent, wav):
        if not os.path.exists(p):
            raise SystemExit(f"missing {p}; run earlier stages first")
    cmd = [FFMPEG, "-y", "-v", "error", "-i", silent, "-i", wav,
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
           "-movflags", "+faststart", "-t", f"{TOTAL:.3f}", OUT_PATH]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError("mux failed:\n" + proc.stderr[-1200:])
    print(f"mux: {OUT_PATH} ({os.path.getsize(OUT_PATH) / 1e6:.2f} MB)", flush=True)
    return OUT_PATH


def stage_assets():
    validate_timeline()
    os.makedirs(BUILD, exist_ok=True)
    base_paths = build_base_chromes()
    card_paths = build_cards()
    captions = build_captions()
    print(f"assets: {len(base_paths)} chrome bases, {len(card_paths)} cards, {len(captions)} caption PNGs", flush=True)
    for c in captions:
        print(f"  {c['index']:03d} {c['t0']:7.2f}-{c['t1']:7.2f} ({c['t1'] - c['t0']:4.2f}s) "
              f"{c['size']:>2}px  {' / '.join(c['lines'])}", flush=True)
    return base_paths, card_paths, captions


def main():
    global BUILD, OUT_PATH
    ap = argparse.ArgumentParser(description="Render the ARA AFRICA artist-spotlight 002 video.")
    ap.add_argument("stage", nargs="?", default="all",
                    choices=["assets", "audio", "video", "mux", "all"])
    ap.add_argument("--limit", type=int, default=None, help="debug: render only first N video segments")
    ap.add_argument("--palette", choices=["blue", "lime"], default="blue",
                    help="blue (default) or lime (Artist Spotlight exception, separate build dir)")
    args = ap.parse_args()

    if args.palette == "lime":
        apply_palette("lime")
        BUILD = os.path.join(HERE, "build_lime")
        OUT_PATH = os.path.join(HERE, OUT_NAME.replace(".mp4", "-lime.mp4"))
        os.makedirs(BUILD, exist_ok=True)

    if args.stage == "audio":
        validate_timeline()
        build_audio()
        return
    base_paths, card_paths, captions = stage_assets()
    if args.stage == "assets":
        return
    if args.stage == "audio":
        build_audio()
        return
    if args.stage == "video":
        build_video(captions, base_paths, card_paths, args.limit)
        return
    if args.stage == "mux":
        mux()
        return
    build_audio()
    build_video(captions, base_paths, card_paths)
    mux()


if __name__ == "__main__":
    main()
