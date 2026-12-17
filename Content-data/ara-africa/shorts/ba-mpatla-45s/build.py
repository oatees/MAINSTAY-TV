"""Build the 45s ARA AFRICA "Ba Mpatla" breakdown (guide cut, no VO yet).

Structure
- Shots cut from Content-data/ara-africa/research/ZuJvFB0yiV4/video.mkv.
- 16:9 source kept whole in a 1080x608 band at y=480 on a blurred copy of itself.
- Header + five caption cards rendered with PIL/Archivo, lyrics burned in.
- Audio: a four-pass intro bed (0:01.0-0:11.2, 0.8s crossfade), four vocal
  quotes, silent VO lane.
- The VO lane stays silent: this file is what the VO is recorded against.

Run:
    python build.py                 # writes ba-mpatla-45s-guide.mp4
    python build.py --vo vo.mp3     # writes ba-mpatla-45s.mp4 with VO
"""

from __future__ import annotations

import argparse
import array
import math
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
SRC = os.path.join(ROOT, "Content-data", "ara-africa", "research", "ZuJvFB0yiV4", "video.mkv")
FONT_DIR = os.path.join(ROOT, "design", "spotlights", "ara-africa", "assets", "fonts")

FFMPEG = (
    r"C:\Users\otsil\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
)

W, H = 1080, 1920
BAND_H = 608
BAND_Y = 480
DUR = 45.0
FPS = 25
SR = 44100
BED_END = 38.4

INK = (17, 24, 39, 255)
WHITE = (255, 255, 255, 255)
SLATE = (203, 213, 225, 255)
BLUE = (37, 99, 235, 255)

CAP_X = 96
SAFE_W = 900

CAP_BOTTOM = 1700
HOOK_BOTTOM = 1620
END_BOTTOM = 1540

SLUG = "ba-mpatla-45s"
LOCKUP = [("ARA AFRICA", WHITE), ("  /  ", SLATE), ("BA MPATLA", SLATE)]
LOCKUP_SUB = "FEAT. @888JackDiasoh"

# master_start, master_end, src_in, src_out
SEGMENTS = [
    (0.00, 0.80, 6.30, 7.10),            # feet walking on the street, clean
    (0.80, 3.35, 14.50, 17.05),          # Q0 hook, in sync
    (3.35, 4.40, 17.30, 18.35),          # bus, clean
    (4.40, 5.60, 7.10, 8.30),            # feet to white trousers by the car
    (5.60, 6.90, 8.30, 9.60),            # white trousers at the car, clean
    (6.90, 8.90, 10.40, 12.40),          # rear-view mirror, clean; VO 1
    (8.90, 9.95, 17.40, 18.45),          # bus, clean
    (9.95, 12.71, 38.48, 41.24),         # Q1 English line, feature room
    (12.71, 13.60, 29.00, 29.89),        # feature room, clean
    (13.60, 15.90, 29.89, 32.19),        # feature room, clean; VO 2
    (15.90, 18.60, 32.37, 35.07),        # white cap and orange shirt, street
    (18.60, 19.60, 19.00, 20.00),        # bus hold under card 2
    (19.60, 22.01, 41.76, 44.17),        # Q2 "switching up my moves", feature room
    (22.01, 23.40, 44.17, 45.56),        # hard cut to the bus, orange shirt
    (23.40, 25.90, 47.60, 50.10),        # car interior, "oska tla ka cheri"
    (25.90, 28.30, 50.60, 53.00),        # orange shirt by the white car
    (28.30, 29.40, 53.20, 54.30),        # white cap at the market under card 3
    (29.40, 32.80, 119.50, 122.90),      # Q3 "im too busy making sure", clean late repeat
    (32.80, 33.20, 123.70, 124.10),      # posse group, clean
    (33.20, 37.70, 148.97, 153.47),      # bus interior crew, clean; VO 4
    (37.70, 38.40, 153.47, 154.17),      # bus group, clean
    (38.40, 40.50, 154.17, 156.27),      # end card over the bus group, clean
    (40.50, 45.00, 157.77, 162.27),      # end card over the car interior, clean
]

# source_in, source_out, master_at
QUOTES = [
    (14.50, 17.05, 0.80),      # o kase mpone le ha o ka leka go mpatla
    (38.48, 41.24, 9.95),      # they been looking for me but i'm not easy to find
    (41.76, 44.17, 19.60),     # switching up my moves ekare ke spina tiger line
    (119.50, 122.90, 29.40),   # im too busy making sure gore zaka e tlala pata
]

# intro bed: source 0:01.0-0:11.2 four times, 0.8s crossfade -> 38.4s
BED_START = 1.0
BED_LEN = 10.2
BED_PASSES = 4
BED_XFADE = 0.8
BED_TARGET_DB = -27.0
QUOTE_TARGET_DB = -18.5
PEAK_CEIL_DB = -1.0

# caption cards: name, start, end
CARDS = [
    ("hook", 0.00, 4.40),
    ("line1", 8.90, 13.60),
    ("line2", 18.60, 23.40),
    ("line3", 28.30, 33.20),
    ("end", 38.40, 45.00),
]


def font(size: int, weight: int = 900) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(FONT_DIR, f"Archivo-{weight}.ttf"), size)


def span_width(spans, f, tracking: float) -> float:
    total = 0.0
    count = 0
    for text, _ in spans:
        for ch in text:
            total += f.getlength(ch)
            count += 1
    return total + tracking * max(0, count - 1)


def fit_size(lines, size: int, weight: int = 900, safe: int = SAFE_W) -> int:
    while size > 40:
        f = font(size, weight)
        tracking = -size * 0.02
        widest = max(span_width(spans, f, tracking) for spans in lines)
        if widest <= safe:
            return size
        size -= 2
    return size


def draw_spans(draw, x: float, baseline: float, spans, f, tracking: float) -> None:
    for text, color in spans:
        for ch in text:
            draw.text((x, baseline), ch, font=f, fill=color, anchor="ls")
            x += f.getlength(ch) + tracking


def gradient(img, y0: int, y1: int, a0: int, a1: int) -> None:
    d = ImageDraw.Draw(img)
    span = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / span
        a = int(a0 + (a1 - a0) * t)
        d.line([(0, y), (W, y)], fill=INK[:3] + (a,))


def make_base() -> str:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gradient(img, 0, 420, 170, 0)
    gradient(img, BAND_Y + BAND_H, 1500, 0, 220)
    gradient(img, 1500, H, 220, 220)

    d = ImageDraw.Draw(img)
    d.rectangle([76, 82, 92, 98], fill=BLUE)

    f = font(26, 700)
    x = 112.0
    for ch in "MAINSTAY TV":
        d.text((x, 104), ch, font=f, fill=WHITE, anchor="ls")
        x += f.getlength(ch) + 2.2

    label = "SONG BREAKDOWN"
    f = font(22, 700)
    tw = sum(f.getlength(c) for c in label) + 3.2 * (len(label) - 1)
    x = W - 76 - tw
    for ch in label:
        d.text((x, 104), ch, font=f, fill=SLATE, anchor="ls")
        x += f.getlength(ch) + 3.2

    # artist / song lockup above the footage band
    size = 64
    while size > 40:
        lf = font(size, 900)
        if span_width(LOCKUP, lf, -size * 0.02) <= SAFE_W:
            break
        size -= 2
    lf = font(size, 900)
    draw_spans(d, 96, 330, LOCKUP, lf, -size * 0.02)
    d.rectangle([56, 330 - int(size * 0.84), 62, 330 + int(size * 0.16)], fill=BLUE)

    if LOCKUP_SUB:
        sf = font(26, 700)
        draw_spans(d, 96, 382, [(LOCKUP_SUB, SLATE)], sf, 26 * 0.14)

    path = os.path.join(HERE, "frame-base.png")
    img.save(path)
    return path


def make_card(name: str, label: str, lines, size: int, bottom: int = CAP_BOTTOM,
              sub=None) -> str:
    size = fit_size(lines, size)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size, 900)
    lead = int(round(size * 1.06))
    cap_h = f.getbbox("H")[3]
    tracking = -size * 0.02

    n = len(lines)
    last_baseline = bottom
    first_baseline = last_baseline - (n - 1) * lead
    top = first_baseline - cap_h

    if label:
        lf = font(23, 700)
        draw_spans(d, CAP_X, top - 46, [(label, SLATE)], lf, 23 * 0.14)

    rule_bottom = last_baseline + (int(size * 0.9) if sub else 10)
    d.rectangle([56, top - 8, 62, rule_bottom], fill=BLUE)

    for i, spans in enumerate(lines):
        draw_spans(d, CAP_X, first_baseline + i * lead, spans, f, tracking)

    if sub:
        sf = font(38, 700)
        y = last_baseline + int(size * 0.9) + 50
        draw_spans(d, CAP_X, y, [(sub, SLATE)], sf, 1.6)

    path = os.path.join(HERE, f"caption-{name}.png")
    img.save(path)
    return path


def make_cards() -> dict[str, str]:
    cards = {
        "hook": make_card(
            "hook", "OPENING LINE",
            [[("O KASE MPONE", WHITE)], [("LE HA O KA LEKA", WHITE)],
             [("GO MPATLA", WHITE)]],
            size=112, bottom=HOOK_BOTTOM,
        ),
        "line1": make_card(
            "line1", "THE FEATURE ANSWERS IN ENGLISH",
            [[("THEY BEEN", WHITE)], [("LOOKING FOR ME", WHITE)],
             [("BUT I'M NOT", WHITE)], [("EASY TO FIND", WHITE)]],
            size=104,
        ),
        "line2": make_card(
            "line2", "THE NEXT LINE",
            [[("SWITCHING UP", WHITE)], [("MY MOVES", WHITE)],
             [("EKARE KE SPINA", WHITE)], [("TIGER LINE", WHITE)]],
            size=104,
        ),
        "line3": make_card(
            "line3", "THE LINE THAT KEEPS COMING BACK",
            [[("IM TOO BUSY MAKING", WHITE)], [("SURE GORE ZAKA", WHITE)],
             [("E TLALA PATA", WHITE)]],
            size=104,
        ),
        "end": make_card(
            "end", "MAINSTAY TV  /  SONG BREAKDOWN",
            [[("ARA AFRICA", SLATE)], [("5 SONGS.", WHITE)], [("5 MOODS.", WHITE)]],
            size=104, bottom=END_BOTTOM,
            sub="NEW MUSIC, WITH CONTEXT.",
        ),
    }
    return cards


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(" ".join(cmd[:8]), "...")
        print(proc.stderr[-1600:])
        raise SystemExit(1)


def measure(src_in: float, src_out: float) -> tuple[float, float]:
    """Return (rms_db, peak_db) for a source audio range."""
    raw = subprocess.run(
        [FFMPEG, "-v", "error", "-ss", f"{src_in:.3f}", "-t", f"{src_out - src_in:.3f}",
         "-i", SRC, "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
        capture_output=True, check=True,
    ).stdout
    samples = array.array("h")
    samples.frombytes(raw[: len(raw) // 2 * 2])
    if not samples:
        return -90.0, -90.0
    peak = max(abs(min(samples)), abs(max(samples))) / 32768.0
    rms = math.sqrt(sum((s / 32768.0) ** 2 for s in samples) / len(samples))
    return 20 * math.log10(max(rms, 1e-9)), 20 * math.log10(max(peak, 1e-9))


def cut_video() -> str:
    tmp_dir = os.path.join(HERE, "tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    parts = []
    for i, (start, end, src_in, src_out) in enumerate(SEGMENTS):
        dur = round(end - start, 3)
        have = min(dur, round(src_out - src_in, 3))
        pad = max(0.0, round(dur - have, 3))
        part = os.path.join(tmp_dir, f"part-{i:02d}.mp4")
        vf = (
            f"scale={W}:{BAND_H}:flags=lanczos,"
            f"fps={FPS},setsar=1,format=yuv420p"
        )
        if pad > 0.015:
            vf += f",tpad=stop_mode=clone:stop_duration={pad + 0.2:.3f}"
        run([
            FFMPEG, "-y", "-ss", f"{src_in:.3f}", "-t", f"{have:.3f}", "-i", SRC,
            "-vf", vf, "-r", str(FPS), "-an", "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", part,
        ])
        parts.append(part)

    list_file = os.path.join(tmp_dir, "parts.txt")
    with open(list_file, "w", encoding="utf-8") as fh:
        for p in parts:
            fh.write(f"file '{p.replace(os.sep, '/')}'\n")

    out = os.path.join(tmp_dir, "cut.mp4")
    run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", list_file,
         "-c", "copy", out])
    return out


def mix_audio(vo: str | None) -> str:
    os.makedirs(os.path.join(HERE, "tmp"), exist_ok=True)
    out = os.path.join(HERE, "tmp", "mix.m4a")

    # bed: intro passes joined with crossfades, faded out under the end card
    bed_rms, _ = measure(BED_START, BED_START + BED_LEN)
    bed_gain = min(2.5, max(0.15, 10 ** ((BED_TARGET_DB - bed_rms) / 20)))
    filters = []
    for k in range(BED_PASSES):
        filters.append(
            f"[0:a]atrim={BED_START:.3f}:{BED_START + BED_LEN:.3f},"
            f"asetpts=PTS-STARTPTS[b{k}]"
        )
    if BED_PASSES == 1:
        bed_last = "b0"
    else:
        for k in range(1, BED_PASSES):
            prev = "b0" if k == 1 else f"bx{k - 1}"
            nxt = f"bx{k}"
            filters.append(
                f"[{prev}][b{k}]acrossfade=d={BED_XFADE:.3f}:c1=tri:c2=tri[{nxt}]"
            )
        bed_last = f"bx{BED_PASSES - 1}"
    filters.append(
        f"[{bed_last}]atrim=0:{BED_END:.3f},asetpts=PTS-STARTPTS,"
        f"volume={bed_gain:.4f},afade=t=out:st=36.4:d=2.0[bedraw]"
    )

    for i, (q_in, q_out, at) in enumerate(QUOTES):
        dur = q_out - q_in
        rms, peak = measure(q_in, q_out)
        gain = 10 ** ((QUOTE_TARGET_DB - rms) / 20)
        gain = min(gain, 10 ** ((PEAK_CEIL_DB - peak) / 20))
        gain = min(2.5, max(0.15, gain))
        filters.append(
            f"[0:a]atrim={q_in:.3f}:{q_out:.3f},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.03,afade=t=out:st={dur - 0.10:.2f}:d=0.10,"
            f"volume={gain:.4f},"
            f"adelay=delays={int(at * 1000)}:all=1[q{i}]"
        )

    inputs = ["-i", SRC]
    speech = "".join(f"[q{i}]" for i in range(len(QUOTES)))
    if vo:
        inputs += ["-i", vo]
        filters.append(
            "[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100,"
            "aformat=sample_fmts=fltp:channel_layouts=stereo,"
            "apad=whole_dur=46,atrim=0:45[vo]"
        )
        speech += "[vo]"

    filters.append(
        f"{speech}amix=inputs={len(QUOTES) + (1 if vo else 0)}:"
        "duration=longest:normalize=0,apad=whole_dur=45[speech]"
    )
    filters.append("[speech]asplit[spk][spm]")
    filters.append(
        "[bedraw][spk]sidechaincompress="
        "threshold=0.03:ratio=6:attack=25:release=350:makeup=1[bed]"
    )
    filters.append(
        "[bed][spm]amix=inputs=2:duration=longest:normalize=0,"
        "alimiter=limit=0.94:level=disabled,afade=t=out:st=44.8:d=0.2,"
        "apad=whole_dur=45[a]"
    )

    run([
        FFMPEG, "-y", *inputs,
        "-filter_complex", ";".join(filters),
        "-map", "[a]", "-t", f"{DUR:.3f}",
        "-c:a", "aac", "-b:a", "192k", out,
    ])
    return out


def composite(cut: str, cards: dict[str, str], mix: str, out_name: str) -> None:
    inputs = ["-i", cut, "-i", cards["__base__"]]
    for name, _, _ in CARDS:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-i", cards[name]]
    inputs += ["-i", mix]

    chains = [
        "[0:v]split[bg0][fg0]",
        "[bg0]scale=270:480:force_original_aspect_ratio=increase,"
        "crop=270:480,boxblur=10:2,scale=1080:1920,"
        "eq=brightness=-0.18:saturation=0.68[bg]",
        f"[bg][fg0]overlay=0:{BAND_Y}[band]",
        "[band][1:v]overlay=0:0[v0]",
    ]
    last = "v0"
    for idx, (name, start, end) in enumerate(CARDS):
        src = idx + 2
        nxt = f"v{idx + 1}"
        chains.append(
            f"[{last}][{src}:v]overlay=0:0:"
            f"enable='between(t,{start:.2f},{end - 0.04:.2f})'[{nxt}]"
        )
        last = nxt

    audio_idx = len(CARDS) + 2
    out = os.path.join(HERE, out_name)
    run([
        FFMPEG, "-y", *inputs,
        "-filter_complex", ";".join(chains),
        "-map", f"[{last}]", "-map", f"{audio_idx}:a",
        "-t", f"{DUR:.3f}",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "copy", "-movflags", "+faststart",
        out,
    ])
    print("wrote", out, os.path.getsize(out))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vo", help="VO recording to mix in (wav/mp3/m4a)")
    args = ap.parse_args()

    cards = make_cards()
    cards["__base__"] = make_base()
    cut = cut_video()
    mix = mix_audio(args.vo)
    composite(cut, cards, mix, f"{SLUG}.mp4" if args.vo else f"{SLUG}-guide.mp4")


if __name__ == "__main__":
    main()
