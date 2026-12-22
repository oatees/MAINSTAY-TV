"""Render the ARA AFRICA artist-spotlight 002 video for YouTube (1920x1080).

Horizontal companion to render_spotlight.py: the same locked edit plan, the
same caption text and timings (build/schedule.json) and the same 223.5 s
loudness-matched audio bed. Edit data (SHOTS, CHAPTERS, AUDIO_SEGS) is
imported from render_spotlight.py so both cuts stay one edit.

Blue on Ink, horizontal:
  - header lockup + rotated sticker (right edge on the 1848 grid)
  - chapter row full width (blue rule, tracked label, title with blue span)
  - left type column: caption cards (blue rule + paper caps), ghost TV, footer
    with @mainstaytv (YouTube handle per DESIGN.md)
  - right 16:9 footage band 1208x680 at (640, 270); Mosetsana letterboxed
  - chapter cards and the end card re-composed wide

Stages: python render_spotlight_youtube.py [assets|video|mux|all] [--limit N]
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess

from PIL import Image, ImageDraw

import render_spotlight as R

W, H = 1920, 1080
BUILD = os.path.join(R.HERE, "build_youtube")
SEGS = os.path.join(BUILD, "segs")
OUT_NAME = "ara-africa-spotlight-3-songs-3-worlds-1920x1080.mp4"
OUT_PATH = os.path.join(R.HERE, OUT_NAME)

# footage band (16:9)
BX, BY, BW, BH = 640, 270, 1208, 680

# left caption column
COL_X = 72
CAP_RULE_W = 8
CAP_TEXT_X = 104
CAP_W = 496
CAP_TOP = 282
CAP_MAX_BOTTOM = 770
CAP_PNG_TOP = 280
CAP_PNG_W = 528
CAP_PNG_H = 500
CAP_SIZES = (64, 58, 52, 46, 40)
CAP_TRACKING_EM = -0.02

HANDLE = "@mainstaytv"  # DESIGN.md: YouTube uses @mainstaytv

GHOST_SIZE = 190
GHOST_XY = (600, 960)  # anchor "rs"


# --------------------------------------------------------------------------
# Base field and chrome
# --------------------------------------------------------------------------

def make_base_yt(with_edge_bar: bool = False) -> Image.Image:
    """Ink ground + soft accent-blue wash (peak 12.5%) from the upper right."""
    import numpy as np

    gw, gh = 96, 54
    xs = np.linspace(0.0, 1.0, gw, dtype=np.float32)
    ys = np.linspace(0.0, 1.0, gh, dtype=np.float32)
    xx, yy = np.meshgrid(xs, ys)
    t = np.clip(0.72 * xx + 0.28 * (1.0 - yy), 0.0, 1.0)
    alpha = t ** 2.2 * 0.125
    base = np.zeros((gh, gw, 3), dtype=np.float32)
    for c in range(3):
        base[:, :, c] = R.INK[c] + (R.BLUE[c] - R.INK[c]) * alpha
    small = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
    img = small.resize((W, H), Image.BICUBIC)
    if with_edge_bar:
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 13, H - 1], fill=R.BLUE)
    return img


def make_edgebar_yt() -> Image.Image:
    return Image.new("RGBA", (14, H), R.BLUE + (255,))


def draw_chrome_yt(img: Image.Image, sticker_label: str = "SPOTLIGHT 002",
                   ghost_size: int = GHOST_SIZE, ghost_xy: tuple[int, int] = GHOST_XY) -> None:
    d = ImageDraw.Draw(img)
    # header lockup
    d.rectangle([72, 56, 99, 83], fill=R.BLUE)
    R.draw_tracked(d, 118, 82, "MAINSTAY TV", R.font(700, 32), R.SOFT, 0.14 * 32)
    # sticker, right edge on the 72 px grid
    st = R.make_sticker(sticker_label)
    img.paste(st, (int(1848 - st.width), int(70 - st.height / 2)), st)
    # ghost TV (texture only, clear of captions)
    d.text(ghost_xy, "TV", font=R.font(900, ghost_size), fill=R.RULE, anchor="rs")
    # footer
    d.rectangle([72, 1000, 1847, 1001], fill=R.RULE)
    d.rectangle([72, 1022, 91, 1041], fill=R.BLUE)
    R.draw_tracked(d, 104, 1041, HANDLE, R.font(700, 28), R.SOFT, 0.10 * 28)
    f_meta = R.font(700, 22)
    meta = "SPOTLIGHT 002"
    trm = 0.16 * 22
    wm = R.tracked_w(meta, f_meta, trm)
    R.draw_tracked(d, 1848 - wm, 1040, meta, f_meta, R.MUTED, trm)


def build_chromes_yt() -> dict[str, str]:
    paths = {}
    for variant, (label, title_spans) in R.CHAPTERS.items():
        img = make_base_yt()
        draw_chrome_yt(img)
        d = ImageDraw.Draw(img)
        d.rectangle([72, 140, 203, 147], fill=R.BLUE)
        R.draw_tracked(d, 72, 176, label, R.font(700, 22), R.SOFT, 0.16 * 22)
        f_title = R.font(900, 46)
        tr = -0.02 * 46
        x = 72
        for text, is_blue in title_spans:
            R.draw_tracked(d, x, 228, text, f_title, R.BLUE if is_blue else R.PAPER, tr)
            x += R.tracked_w(text, f_title, tr)
            if text.endswith(" "):
                x += 0.12 * 46
        p = os.path.join(BUILD, f"base_{variant}.png")
        img.save(p)
        paths[variant] = p
    return paths


# --------------------------------------------------------------------------
# Chapter cards and end card (wide)
# --------------------------------------------------------------------------

def fit_yt(lines, weight, max_w, max_size, tracking_em=-0.04, min_size=40) -> int:
    for size in range(max_size, min_size - 1, -1):
        f = R.font(weight, size)
        tr = tracking_em * size
        if all(R.tracked_w(line, f, tr) <= max_w for line in lines):
            return size
    return min_size


def build_cards_yt() -> dict[str, str]:
    paths = {}
    cards = [
        ("card01", "FIRST WORLD", "01", ["KALAHARI", "FREESTYLE"], "THE FIELD"),
        ("card02", "SECOND WORLD", "02", ["MOSETSANA"], "GOLD, THEN BLUE"),
        ("card03", "THIRD WORLD", "03", ["BADIMO BA", "MPITSA"], "THE MIC"),
    ]
    for name, label, num, title_lines, descriptor in cards:
        img = make_base_yt(with_edge_bar=True)
        draw_chrome_yt(img)
        d = ImageDraw.Draw(img)
        R.draw_tracked(d, 72, 300, label, R.font(700, 30), R.SOFT, 0.18 * 30)
        # descriptor on the label line, right-aligned
        f_desc = R.font(700, 28)
        trd = 0.16 * 28
        wd = R.tracked_w(descriptor, f_desc, trd)
        R.draw_tracked(d, 1848 - wd, 300, descriptor, f_desc, R.BODY, trd)
        # giant number
        f_num = R.font(900, 350)
        R.draw_tracked(d, 62, 760, num, f_num, R.BLUE, -0.045 * 350)
        # blue rule under the number
        d.rectangle([72, 812, 291, 822], fill=R.BLUE)
        # title block, right of the number, bottom-aligned to the number
        size = fit_yt(title_lines, 900, 1288, 150)
        f_t = R.font(900, size)
        trt = -0.035 * size
        lead = int(round(size * 0.90))
        ch = R.cap_h(f_t)
        last_base = 760
        first_base = last_base - (len(title_lines) - 1) * lead
        for i, line in enumerate(title_lines):
            R.draw_tracked(d, 560, first_base + i * lead, line, f_t, R.PAPER, trt)
        p = os.path.join(BUILD, f"{name}.png")
        img.save(p)
        paths[name] = p

    # end card
    img = make_base_yt(with_edge_bar=True)
    draw_chrome_yt(img, sticker_label="HERE TO STAY", ghost_size=260, ghost_xy=(1848, 970))
    d = ImageDraw.Draw(img)
    R.draw_tracked(d, 72, 268, "ARTIST SPOTLIGHT · ARA AFRICA", R.font(700, 24), R.SOFT, 0.16 * 24)

    hero_lines = ["3 SONGS.", "3 WORLDS."]
    hs = fit_yt(hero_lines, 900, 860, 170)
    fh = R.font(900, hs)
    trh = -0.04 * hs
    hlead = int(round(hs * 0.90))
    hbase = 330 + R.cap_h(fh)
    R.draw_tracked(d, 64, hbase, hero_lines[0], fh, R.PAPER, trh)
    R.draw_tracked(d, 64, hbase + hlead, hero_lines[1], fh, R.BLUE, trh)
    hb = hbase + hlead
    d.rectangle([72, hb + 54, 291, hb + 64], fill=R.BLUE)

    # ranked list (editor order, not a chart) - right field
    lx = 1000
    row_h = 80
    top = 330
    rows = [("01", "KALAHARI FREESTYLE"), ("02", "MOSETSANA"), ("03", "BADIMO BA MPITSA")]
    f_row = R.font(900, 46)
    d.rectangle([lx, top, 1848, top + 1], fill=R.RULE)
    for i, (rank, title) in enumerate(rows):
        y0 = top + i * row_h
        base = y0 + 22 + R.cap_h(f_row)
        R.draw_tracked(d, lx, base, rank, f_row, R.SOFT, -0.02 * 46)
        R.draw_tracked(d, lx + 124, base, title, f_row, R.PAPER, -0.02 * 46)
        d.rectangle([lx, y0 + row_h, 1848, y0 + row_h + 1], fill=R.RULE)

    # tagline
    ft = R.font(900, 64)
    tlead = int(round(64 * 0.98))
    tbase = hb + 130
    R.draw_tracked(d, 72, tbase, "ONE ARTIST WHO'S", ft, R.PAPER, -0.03 * 64)
    R.draw_tracked(d, 72, tbase + tlead, "HERE TO STAY.", ft, R.BLUE, -0.03 * 64)

    # outro lockup
    fo = R.font(900, 68)
    ob = tbase + tlead + 84
    R.draw_tracked(d, 68, ob, "MAINSTAY.", fo, R.PAPER, -0.03 * 68)
    R.draw_tracked(d, 72, ob + 46, "NEW MUSIC, WITH CONTEXT.", R.font(700, 27), R.SOFT, 0.16 * 27)

    p = os.path.join(BUILD, "end.png")
    img.save(p)
    paths["end"] = p
    return paths


# --------------------------------------------------------------------------
# Captions (left column)
# --------------------------------------------------------------------------

def layout_caption_yt(text: str):
    words = R.parse_spans(text.upper())
    for size in CAP_SIZES:
        fnt = R.font(900, size)
        tr = CAP_TRACKING_EM * size
        lines = R.wrap_balanced(words, fnt, CAP_W, tr, max_lines=5)
        if not lines:
            continue
        lead = int(round(size * 1.05))
        ch = R.cap_h(fnt)
        block_h = (len(lines) - 1) * lead + ch
        if CAP_TOP + block_h <= CAP_MAX_BOTTOM:
            return {"size": size, "lead": lead, "lines": lines, "cap_h": ch}
    raise RuntimeError(f"caption does not fit: {text}")


def draw_caption_png_yt(idx: int, layout: dict) -> str:
    img = Image.new("RGBA", (CAP_PNG_W, CAP_PNG_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fnt = R.font(900, layout["size"])
    tr = CAP_TRACKING_EM * layout["size"]
    top = CAP_TOP - CAP_PNG_TOP + 4
    baseline = top + layout["cap_h"]
    bar_bottom = baseline + (len(layout["lines"]) - 1) * layout["lead"] + 5
    d.rectangle([0, top + 2, CAP_RULE_W - 1, bar_bottom], fill=R.BLUE + (255,))
    for i, line in enumerate(layout["lines"]):
        R.draw_words(d, CAP_TEXT_X - COL_X, baseline + i * layout["lead"], line, fnt, tr)
    p = os.path.join(BUILD, f"cap_{idx:03d}.png")
    img.save(p)
    return p


def build_captions_yt() -> list[dict]:
    sched = json.load(open(os.path.join(R.BUILD, "schedule.json"), encoding="utf-8"))
    caps = []
    for c in sched:
        lay = layout_caption_yt(c["text"])
        png = draw_caption_png_yt(c["index"], lay)
        caps.append({
            "index": c["index"], "t0": c["t0"], "t1": c["t1"], "text": c["text"],
            "png": png, "size": lay["size"],
            "lines": [" ".join(w for w, _ in line) for line in lay["lines"]],
        })
    return caps


# --------------------------------------------------------------------------
# Video
# --------------------------------------------------------------------------

def encode_segment_yt(idx: int, seg: dict, bases: dict, cards: dict, edge_path: str) -> str:
    out = os.path.join(SEGS, f"seg_{idx:04d}.mp4")
    shot = seg["shot"]
    n = seg["n"]
    dur = n / R.FPS
    tail = ["-frames:v", str(n), "-fps_mode", "passthrough",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
            "-pix_fmt", "yuv420p", "-an",
            "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709", "-color_range", "tv", out]

    if shot["kind"] == "card":
        cmd = [R.FFMPEG, "-y", "-v", "error",
               "-loop", "1", "-framerate", "30", "-t", f"{dur + 0.1:.4f}",
               "-i", cards[shot["card"]],
               "-filter_complex",
               "[0:v]fps=30,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p[v]",
               "-map", "[v]", *tail]
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        return out

    caption_png = seg["cap"]["png"] if seg["cap"] else None

    if shot["kind"] == "shot":
        src = shot["src"]
        speed = shot["speed"]
        src_off = shot["src_start"] + (seg["t0"] - shot["t0"]) * speed
        src_dur = dur * speed + 0.30
        inputs = ["-loop", "1", "-framerate", "30", "-t", f"{dur + 0.1:.4f}",
                  "-i", bases[shot["chrome"]],
                  "-ss", f"{src_off:.4f}", "-t", f"{src_dur:.4f}", "-i", R.video_path(src)]
        next_idx = 2
        if caption_png:
            inputs += ["-i", caption_png]
            next_idx = 3
        edge_idx = next_idx
        inputs += ["-i", edge_path]
        if shot["treatment"] == "letterbox":
            gscale = (f"scale={BW}:{BH}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=bicubic,"
                      f"pad={BW}:{BH}:(ow-iw)/2:(oh-ih)/2:color=0x0B1220")
        else:
            gscale = (f"scale={BW}:{BH}:force_original_aspect_ratio=increase:force_divisible_by=2:flags=bicubic,"
                      f"crop={BW}:{BH}")
        fc = "[0:v]format=rgb24[bg];[1:v]" + gscale + ",setsar=1"
        if speed != 1.0:
            fc += f",setpts=(PTS-STARTPTS)/{speed:.6f},fps=30"
        else:
            fc += ",setpts=PTS-STARTPTS"
        fc += f",format=rgb24[f];[bg][f]overlay={BX}:{BY}:eof_action=pass[o1];"
        cur = "o1"
        if caption_png:
            fc += f"[{cur}][2:v]overlay={COL_X}:{CAP_PNG_TOP}:eof_action=repeat[o2];"
            cur = "o2"
        fc += (f"[{cur}][{edge_idx}:v]overlay=0:0:eof_action=repeat[o3];"
               "[o3]fps=30,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p[v]")
    else:  # triptych
        panels = shot["panels"]
        inputs = ["-loop", "1", "-framerate", "30", "-t", f"{dur + 0.1:.4f}",
                  "-i", bases[shot["chrome"]]]
        for src, pstart in panels:
            off = pstart + (seg["t0"] - shot["t0"])
            inputs += ["-ss", f"{off:.4f}", "-t", f"{dur + 0.30:.4f}", "-i", R.video_path(src)]
        next_idx = 4
        if caption_png:
            inputs += ["-i", caption_png]
            next_idx = 5
        edge_idx = next_idx
        inputs += ["-i", edge_path]
        pw = BW // 3
        fc = ("[0:v]format=rgb24[bg];"
              f"[1:v]scale=-2:{BH}:flags=bicubic,crop={pw}:{BH},setsar=1,setpts=PTS-STARTPTS,fps=30,format=rgb24[a];"
              f"[2:v]scale=-2:{BH}:flags=bicubic,crop={pw}:{BH},setsar=1,setpts=PTS-STARTPTS,fps=30,format=rgb24[b];"
              f"[3:v]scale=-2:{BH}:flags=bicubic,crop={pw}:{BH},setsar=1,setpts=PTS-STARTPTS,fps=30,format=rgb24[c];"
              "[a][b][c]hstack=inputs=3[tri];"
              f"[bg][tri]overlay={BX}:{BY}:eof_action=pass[o1];")
        cur = "o1"
        if caption_png:
            fc += f"[{cur}][4:v]overlay={COL_X}:{CAP_PNG_TOP}:eof_action=repeat[o2];"
            cur = "o2"
        fc += (f"[{cur}][{edge_idx}:v]overlay=0:0:eof_action=repeat[o3];"
               "[o3]fps=30,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p[v]")

    cmd = [R.FFMPEG, "-y", "-v", "error", *inputs, "-filter_complex", fc,
           "-map", "[v]", *tail]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"segment {idx} failed:\n{proc.stderr[-1500:]}\nFC: {fc}")
    return out


def build_video_yt(captions: list, bases: dict, cards: dict, limit: int | None = None) -> str:
    segs = R.elementary_segments(captions)
    if os.path.isdir(SEGS):
        shutil.rmtree(SEGS)
    os.makedirs(SEGS)
    edge_path = os.path.join(BUILD, "edgebar.png")
    make_edgebar_yt().save(edge_path)
    paths = []
    todo = segs if limit is None else segs[:limit]
    for i, seg in enumerate(todo):
        paths.append(encode_segment_yt(i, seg, bases, cards, edge_path))
        if i % 10 == 0 or i == len(todo) - 1:
            print(f"  seg {i + 1}/{len(todo)}  {seg['t0']:7.3f}-{seg['t1']:7.3f}  "
                  f"{seg['shot']['kind']:8s} {seg['shot'].get('src', '')}  "
                  f"cap={seg['cap']['index'] if seg['cap'] else '-'}", flush=True)
    if limit is not None:
        print("limit set; stopping before concat", flush=True)
        return SEGS

    list_file = os.path.join(BUILD, "segs.txt")
    with open(list_file, "w", encoding="utf-8") as fh:
        for p in paths:
            fh.write("file '" + p.replace("\\", "/") + "'\n")
    silent = os.path.join(BUILD, "video_silent.mp4")
    proc = subprocess.run(
        [R.FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", list_file,
         "-c", "copy", "-movflags", "+faststart", silent],
        capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError("concat failed:\n" + proc.stderr[-1200:])
    info = R.probe_video(silent)
    print(f"video: {silent}  {info['width']}x{info['height']}  {info['fps']} fps  "
          f"{info['frames']} frames  {info['duration']:.3f}s", flush=True)
    if info["frames"] != R.TOTAL_FRAMES:
        print(f"WARNING: expected {R.TOTAL_FRAMES} frames, got {info['frames']}", flush=True)
    return silent


def mux_yt() -> str:
    silent = os.path.join(BUILD, "video_silent.mp4")
    wav = os.path.join(R.BUILD, "audio_mix.wav")
    if not os.path.exists(wav):
        wav = R.build_audio()
    for p in (silent, wav):
        if not os.path.exists(p):
            raise SystemExit(f"missing {p}; run earlier stages first")
    cmd = [R.FFMPEG, "-y", "-v", "error", "-i", silent, "-i", wav,
           "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
           "-movflags", "+faststart", "-t", f"{R.TOTAL:.3f}", OUT_PATH]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError("mux failed:\n" + proc.stderr[-1200:])
    print(f"mux: {OUT_PATH} ({os.path.getsize(OUT_PATH) / 1e6:.2f} MB)", flush=True)
    return OUT_PATH


def stage_assets_yt():
    R.validate_timeline()
    os.makedirs(BUILD, exist_ok=True)
    bases = build_chromes_yt()
    cards = build_cards_yt()
    captions = build_captions_yt()
    print(f"assets: {len(bases)} chrome bases, {len(cards)} cards, {len(captions)} caption PNGs", flush=True)
    for c in captions:
        print(f"  {c['index']:03d} {c['t0']:7.2f}-{c['t1']:7.2f} ({c['t1'] - c['t0']:4.2f}s) "
              f"{c['size']:>2}px  {' / '.join(c['lines'])}", flush=True)
    return bases, cards, captions


def main():
    global BUILD, SEGS, OUT_PATH
    ap = argparse.ArgumentParser(description="Render the ARA AFRICA spotlight 002 for YouTube (1920x1080).")
    ap.add_argument("stage", nargs="?", default="all", choices=["assets", "video", "mux", "all"])
    ap.add_argument("--limit", type=int, default=None, help="debug: render only first N video segments")
    ap.add_argument("--palette", choices=["blue", "lime"], default="blue",
                    help="blue (default) or lime (Artist Spotlight exception, separate build dir)")
    args = ap.parse_args()

    if args.palette == "lime":
        R.apply_palette("lime")
        BUILD = os.path.join(R.HERE, "build_youtube_lime")
        SEGS = os.path.join(BUILD, "segs")
        OUT_PATH = os.path.join(R.HERE, OUT_NAME.replace(".mp4", "-lime.mp4"))
        os.makedirs(BUILD, exist_ok=True)

    bases, cards, captions = stage_assets_yt()
    if args.stage == "assets":
        return
    if args.stage == "video":
        build_video_yt(captions, bases, cards, args.limit)
        return
    if args.stage == "mux":
        mux_yt()
        return
    build_video_yt(captions, bases, cards)
    mux_yt()


if __name__ == "__main__":
    main()
