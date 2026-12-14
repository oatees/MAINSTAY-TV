"""Build the 45s Flow Jones Jr. "4Sho" breakdown (guide cut, no VO yet).

Structure
- 13 shots cut from research/kOcDw_soA4w/video.mp4.
- Full 16:9 frame kept in a 1080x608 band on a blurred copy of itself.
- Header + five caption cards rendered with PIL/Archivo, lyrics burned in.
- Audio: a 3.811 s intro loop as the bed, four vocal quotes, silent VO lane.
- The VO lane stays silent: this file is what the VO is recorded against.

Run:
    python build.py                 # writes 4sho-45s-guide.mp4
    python build.py --vo vo.mp3     # writes 4sho-45s.mp4 with the VO mixed in
"""

from __future__ import annotations

import argparse
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
HERE = os.path.join(ROOT, "Content-data", "flow-jones-jr", "4sho-breakdown-45s")
SRC = os.path.join(ROOT, "research", "kOcDw_soA4w", "video.mp4")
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

INK = (17, 24, 39, 255)
WHITE = (255, 255, 255, 255)
SLATE = (203, 213, 225, 255)
BLUE = (37, 99, 235, 255)

CAP_X = 96
SAFE_W = 900

CAP_BOTTOM = 1700
HOOK_BOTTOM = 1620
END_BOTTOM = 1540

# master_start, master_end, src_in, src_out
SEGMENTS = [
    (0.00, 2.20, 0.00, 2.20),        # two women, teal kitchen
    (2.20, 3.75, 2.20, 3.75),        # extreme close-up, hands, teeth
    (3.75, 9.40, 50.00, 55.65),      # Flow close, chain, hands
    (9.40, 9.90, 84.60, 85.10),      # grillz punch-in
    (9.90, 11.76, 92.10, 93.96),     # line 1 quote, in sync
    (11.76, 18.60, 93.96, 100.80),   # Tyran to the group
    (18.60, 19.60, 95.20, 96.20),    # card 2 holds
    (19.60, 21.52, 95.88, 97.80),    # line 2 quote, in sync
    (21.52, 28.60, 97.80, 104.88),   # Tyran arms up, dancers
    (28.60, 29.30, 114.60, 115.30),  # whip-pan blur
    (29.30, 31.82, 115.78, 118.30),  # line 3 quote, Flow reacts
    (31.82, 38.40, 118.30, 124.88),  # Tyran full body to doorway
    (38.40, 45.00, 136.80, 143.40),  # end card, room going dark
]

# source_in, source_out, master_at
QUOTES = [
    (7.20, 8.84, 0.80),      # Okay for sure, for sure
    (92.10, 93.96, 9.90),    # Getting money is really the ethos
    (95.88, 97.80, 19.60),   # I'm just minding my business like CEO
    (115.78, 118.36, 29.30),  # My daughter be playing on Persian rugs
]

# the intro is a two-bar loop; 3.811 s measured at 126 BPM
BED_IN = 1.31
BED_LOOP = 3.811

# caption cards: name, start, end
CARDS = [
    ("hook", 0.00, 4.40),
    ("line1", 8.90, 13.60),
    ("line2", 18.60, 23.30),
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
    lock = [("FLOW JONES JR.", WHITE), ("  /  ", SLATE), ("4SHO", SLATE)]
    f = font(64, 900)
    draw_spans(d, 96, 330, lock, f, -64 * 0.02)
    d.rectangle([56, 276, 62, 342], fill=BLUE)

    sf = font(26, 700)
    draw_spans(d, 96, 382, [("FEAT. YUNG TYRAN", SLATE)], sf, 26 * 0.14)

    path = os.path.join(HERE, "frame-base.png")
    img.save(path)
    return path


def make_card(name: str, label: str, lines, size: int, bottom: int = CAP_BOTTOM,
              sub: list | None = None) -> str:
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
        draw_spans(d, CAP_X, y, [(sub[0], SLATE)], sf, 1.6)

    path = os.path.join(HERE, f"caption-{name}.png")
    img.save(path)
    return path


def make_cards() -> dict[str, str]:
    return {
        "hook": make_card(
            "hook", "HOOK",
            [[("OKAY FOR", SLATE)], [("SURE", WHITE)]],
            size=140, bottom=HOOK_BOTTOM,
        ),
        "line1": make_card(
            "line1", "GUEST VERSE 01",
            [[("GETTING MONEY IS", SLATE)], [("REALLY THE ETHOS", WHITE)]],
            size=96,
        ),
        "line2": make_card(
            "line2", "GUEST VERSE 02",
            [[("I'M JUST", SLATE)], [("MINDING MY BUSINESS", SLATE)],
             [("LIKE", SLATE), (" CEO", WHITE)]],
            size=92,
        ),
        "line3": make_card(
            "line3", "GUEST VERSE 03",
            [[("MY DAUGHTER BE", SLATE)], [("PLAYING ON", SLATE)],
             [("PERSIAN RUGS", WHITE)]],
            size=92,
        ),
        "end": make_card(
            "end", "MAINSTAY TV  /  SONG BREAKDOWN",
            [[("SAME BEAT.", WHITE)], [("BETTER VERSE.", WHITE)]],
            size=112, bottom=END_BOTTOM,
            sub=["NEW MUSIC, WITH CONTEXT."],
        ),
    }


def run(cmd: list[str]) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        print(" ".join(cmd[:8]), "...")
        print(proc.stderr[-1600:])
        raise SystemExit(1)


def cut_video() -> str:
    tmp_dir = os.path.join(HERE, "tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    parts = []
    for i, (start, end, src_in, src_out) in enumerate(SEGMENTS):
        dur = round(end - start, 3)
        part = os.path.join(tmp_dir, f"part-{i:02d}.mp4")
        vf = (
            f"scale={W}:{BAND_H}:flags=lanczos,"
            f"fps={FPS},setsar=1,format=yuv420p"
        )
        run([
            FFMPEG, "-y", "-ss", f"{src_in:.3f}", "-t", f"{dur:.3f}", "-i", SRC,
            "-vf", vf, "-r", str(FPS), "-an",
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
    loop_samples = int(round(BED_LOOP * SR))
    fade = 0.004
    filters = [
        # bed: the two-bar intro loop, faded at each seam so it cannot click
        f"[0:a]atrim={BED_IN:.3f}:{BED_IN + BED_LOOP:.3f},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d={fade},"
        f"afade=t=out:st={BED_LOOP - fade:.3f}:d={fade},"
        f"aloop=loop=20:size={loop_samples},atrim=0:{DUR - 6.6:.3f},"
        "volume=0.18,afade=t=out:st=36.4:d=2.0[bedraw]",
    ]
    for i, (q_in, q_out, at) in enumerate(QUOTES):
        dur = q_out - q_in
        filters.append(
            f"[0:a]atrim={q_in}:{q_out},asetpts=PTS-STARTPTS,"
            f"afade=t=in:st=0:d=0.03,afade=t=out:st={dur - 0.10:.2f}:d=0.10,"
            f"volume=0.34,"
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
    composite(cut, cards, mix, "4sho-45s.mp4" if args.vo else "4sho-45s-guide.mp4")


if __name__ == "__main__":
    main()
