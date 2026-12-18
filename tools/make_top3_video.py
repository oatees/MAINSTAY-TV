"""Build the weekly Top 3 video (16:9) from source excerpts, with a text-only fallback.

Preflight checks every research/<video-id>/video.mp4 before rendering. If all
three clips exist, have video + audio, and cover their excerpt window, the
script renders 25-second excerpts with normalised audio and Blue on Ink lower
thirds. If any clip is missing or invalid, it falls back to the text-only
motion-card video (silent).

Run:
    python3 tools/make_top3_video.py                 # render (source or fallback)
    python3 tools/make_top3_video.py --preflight     # check clips only
    python3 tools/make_top3_video.py --text-only     # force text-only cards

Order is the countdown order (3 -> 2 -> 1), which is not the same as the
package ranking stored in agent/mainstay.db.

Output: Content-data/top3/<WEEK>/top3-<WEEK>.mp4
Vertical counterpart: tools/make_top3_vertical.py
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BUILD_TEXT = ROOT / ".tools_cache" / "top3_video"
BUILD_SOURCE = ROOT / ".tools_cache" / "top3_source"
FONT_PATH = Path(os.environ.get("MAINSTAY_FONT", "/tmp/fonts/Archivo.ttf"))
FONT_DIR = ROOT / "design" / "spotlights" / "ara-africa" / "assets" / "fonts"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

WEEK = "2026-W51"
DISPLAY_WEEK = "WEEK 51"
CATEGORY = "SA HIP-HOP"

FPS = 25
SEGMENT_SECONDS = 25
SOURCE_INTRO_SECONDS = 5
SOURCE_OUTRO_SECONDS = 6

# Text-only fallback timing (30 seconds total).
TEXT_INTRO_SECONDS = 4
TEXT_TRACK_SECONDS = 7
TEXT_OUTRO_SECONDS = 5

# Countdown order: #3 first, #1 last. Stored order remains editor-supplied:
# 01 Gino Luka, 02 MACK., 03 ZIS & The Curator.
# Excerpt starts are chosen from the research notes; check them by ear before
# publishing once the source clips are available.
TRACKS = [
    dict(pos=3, title="Deep In My Heart", artist="ZIS & The Curator",
         src="research/cxVWKLM7QjA/video.mp4", start=12),
    dict(pos=2, title="Time O’clock", artist="MACK.",
         src="research/31NhhaS12DU/video.mp4", start=0),
    dict(pos=1, title="Crash Out Like Ye", artist="Gino Luka",
         src="research/bSFHXYu2Rnk/video.mp4", start=0),
]

HANDLE_LANDSCAPE = "@mainstaytv"
HANDLE_VERTICAL = "@mainstaytv · @mainstaytv267"

INK = (11, 18, 32)
BLUE = (59, 140, 255)
BLUE_SOFT = (156, 196, 255)
PAPER = (246, 248, 252)
BODY = (199, 211, 230)
MUTED = (131, 149, 176)
RULE = (34, 49, 74)

W_SRC, H_SRC = 1080, 1920
SOURCE_FRAME_H = 608
SOURCE_FRAME_Y = 490


# ---------------------------------------------------------------------------
# Shared drawing helpers
# ---------------------------------------------------------------------------

def font(size: int, weight: int = 900, width: int = 100) -> ImageFont.FreeTypeFont:
    if FONT_PATH.exists():
        f = ImageFont.truetype(str(FONT_PATH), size)
        try:
            f.set_variation_by_axes([weight, width])
        except Exception:
            pass
        return f
    static = "Archivo-900.ttf" if weight >= 800 else "Archivo-700.ttf" if weight >= 600 else "Archivo-400.ttf"
    return ImageFont.truetype(str(FONT_DIR / static), size)


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def ease_out(p: float) -> float:
    return 1 - (1 - p) ** 3


def reveal(t: float, dur: float, delay: float) -> tuple[float, float]:
    """Return (alpha, y-offset) for a staggered enter and soft scene exit."""
    p = ease_out(clamp((t - delay) / 0.42))
    out = 1 - ease_out(clamp((t - (dur - 0.30)) / 0.30))
    return p * out, (1 - p) * 26


def rgba(color: tuple[int, int, int], alpha: float) -> tuple[int, int, int, int]:
    return (color[0], color[1], color[2], int(round(255 * clamp(alpha))))


def tracked_width(text: str, fnt: ImageFont.FreeTypeFont, tracking: float) -> float:
    return sum(fnt.getlength(ch) for ch in text) + tracking * max(len(text) - 1, 0)


def tracked(draw, xy, text: str, fnt, color, tracking: float = 3.0, alpha: float = 1.0):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=rgba(color, alpha))
        x += fnt.getlength(ch) + tracking
    return x


def wrap(draw, text: str, fnt, max_width: float) -> list[str]:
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


def fit(draw, text: str, max_width: float, start: int, minimum: int,
        weight: int = 900) -> ImageFont.FreeTypeFont:
    size = start
    while size > minimum and draw.textlength(text, font=font(size, weight)) > max_width:
        size -= 2
    return font(size, weight)


def make_sticker(text: str, size: int, angle: float = -4.0):
    fnt = font(size, 800)
    tracking = 2.2
    tw = tracked_width(text, fnt, tracking)
    pad_x, pad_y = 22, 12
    w = int(tw + pad_x * 2)
    h = int(size * 1.25 + pad_y * 2)
    margin = 24
    layer = Image.new("RGBA", (w + margin * 2, h + margin * 2), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rectangle([margin, margin, margin + w, margin + h], fill=rgba(BLUE, 1))
    bbox = ld.textbbox((0, 0), text, font=fnt)
    ty = margin + (h - (bbox[3] - bbox[1])) / 2 - bbox[1]
    tracked(ld, (margin + pad_x, ty), text, fnt, INK, tracking)
    rotated = layer.rotate(angle, resample=Image.Resampling.BICUBIC, expand=False)
    return rotated, w, h, margin


def lockup(draw, x: int, y: int, size: int, square: int):
    sq_y = y + int(size * 0.30)
    draw.rectangle([x, sq_y, x + square, sq_y + square], fill=rgba(BLUE, 1))
    tracked(draw, (x + square + 14, y), "MAINSTAY  ·  WEEKLY TOP 3",
            font(size, 700), BLUE_SOFT, size * 0.16)


def footer(draw, x: int, y: int, handle: str, size: int):
    fnt = font(size, 500)
    draw.text((x + size, y), handle, font=fnt, fill=rgba(MUTED, 1))
    bbox = draw.textbbox((x + size, y), handle, font=fnt)
    mid = (bbox[1] + bbox[3]) // 2
    sq = max(8, size // 3)
    draw.rectangle([x, mid - sq // 2, x + sq, mid + sq // 2], fill=rgba(BLUE, 1))


def build_base(w: int, h: int, vertical: bool) -> Image.Image:
    """Ink ground, blue wash, ghost TV, edge bar, lockup, sticker and footer."""
    img = Image.new("RGBA", (w, h), rgba(INK, 1))
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    start = int(w * (0.42 if vertical else 0.48))
    span = max(w - start, 1)
    for x in range(start, w):
        t = (x - start) / span
        wd.line([(x, 0), (x, h)], fill=rgba(BLUE, (30 / 255) * (t ** 1.3)))
    img = Image.alpha_composite(img, wash)

    d = ImageDraw.Draw(img)
    edge_w = 15 if vertical else 11
    left = 72 if vertical else 64
    right = w - left

    if vertical:
        ghost = font(560, 900)
        gb = d.textbbox((0, 0), "TV", font=ghost)
        d.text((w - (gb[2] - gb[0]) - 36, 1030), "TV", font=ghost, fill=rgba(RULE, 1))
        d.rectangle([0, 0, edge_w, h], fill=rgba(BLUE, 1))
        lockup(d, left, 126, 26, 15)
        sticker, sw, sh, margin = make_sticker(DISPLAY_WEEK, 24)
        img.alpha_composite(sticker, (right - sw - margin, 116 - margin))
        d = ImageDraw.Draw(img)
        band_y, band_h = 1360, 72
        d.rectangle([0, band_y, w, band_y + band_h], fill=rgba(BLUE, 1))
        tf = font(24, 800)
        t_text = "NEW TOP 3 EVERY WEEK  ·  HERE TO STAY"
        tw = tracked_width(t_text, tf, 2.6)
        tb = d.textbbox((0, 0), t_text, font=tf)
        ty = band_y + (band_h - (tb[3] - tb[1])) / 2 - tb[1]
        tracked(d, ((w - tw) / 2, ty), t_text, tf, INK, 2.6)
        footer(d, left, 1484, HANDLE_VERTICAL, 28)
    else:
        ghost = font(420, 900)
        gb = d.textbbox((0, 0), "TV", font=ghost)
        d.text((w - (gb[2] - gb[0]) - 40, h - (gb[3] - gb[1]) - 10), "TV",
               font=ghost, fill=rgba(RULE, 1))
        d.rectangle([0, 0, edge_w, h], fill=rgba(BLUE, 1))
        lockup(d, left, 50, 20, 12)
        sticker, sw, sh, margin = make_sticker(DISPLAY_WEEK, 20)
        img.alpha_composite(sticker, (right - sw - margin, 42 - margin))
        d = ImageDraw.Draw(img)
        footer(d, left, 654, HANDLE_LANDSCAPE, 26)

    return img


# ---------------------------------------------------------------------------
# Text-only motion-card fallback
# ---------------------------------------------------------------------------

def draw_intro(draw, t: float, dur: float, vertical: bool):
    w = 1080 if vertical else 1280
    left = 72 if vertical else 64
    if vertical:
        y = 260
        tf = font(280, 900)
        a, dy = reveal(t, dur, 0.05)
        if a > 0:
            top_w = draw.textlength("TOP", font=tf)
            draw.text((left - 6, y + dy), "TOP", font=tf, fill=rgba(PAPER, a))
            draw.text((left - 6 + top_w + 34, y + dy), "3", font=tf, fill=rgba(BLUE, a))
        tb = draw.textbbox((left - 6, y), "TOP", font=tf)
        rule_y = tb[3] + 40

        a, dy = reveal(t, dur, 0.20)
        if a > 0:
            draw.rectangle([left, rule_y + dy, left + 180, rule_y + 9 + dy],
                           fill=rgba(BLUE, a))
        a, dy = reveal(t, dur, 0.28)
        if a > 0:
            cf = font(64, 900)
            draw.text((left, rule_y + 42 + dy), CATEGORY, font=cf, fill=rgba(PAPER, a))
            cb = draw.textbbox((left, rule_y + 42), CATEGORY, font=cf)
            tracked(draw, (left, cb[3] + 28 + dy), "NEW TOP 3 EVERY WEEK",
                    font(24, 700), MUTED, 3.2, a)
    else:
        y = 84
        tf = font(148, 900)
        a, dy = reveal(t, dur, 0.05)
        if a > 0:
            top_w = draw.textlength("TOP", font=tf)
            draw.text((left - 6, y + dy), "TOP", font=tf, fill=rgba(PAPER, a))
            draw.text((left - 6 + top_w + 26, y + dy), "3", font=tf, fill=rgba(BLUE, a))
        tb = draw.textbbox((left - 6, y), "TOP", font=tf)
        rule_y = tb[3] + 62

        a, dy = reveal(t, dur, 0.20)
        if a > 0:
            draw.rectangle([left, rule_y + dy, left + 120, rule_y + 6 + dy],
                           fill=rgba(BLUE, a))
        a, dy = reveal(t, dur, 0.28)
        if a > 0:
            cf = font(44, 900)
            draw.text((left, rule_y + 32 + dy), CATEGORY, font=cf, fill=rgba(PAPER, a))
            cb = draw.textbbox((left, rule_y + 32), CATEGORY, font=cf)
            tracked(draw, (left, cb[3] + 24 + dy), "NEW TOP 3 EVERY WEEK",
                    font(17, 700), MUTED, 2.4, a)


def draw_outro(draw, t: float, dur: float, vertical: bool):
    w = 1080 if vertical else 1280
    left = 72 if vertical else 64
    max_w = w - left * 2
    if vertical:
        y = 236
        lines = [("NEW", PAPER), ("TOP 3", PAPER), ("EVERY WEEK", BLUE)]
        for i, (text, color) in enumerate(lines):
            f = fit(draw, text, max_w, 160, 70)
            a, dy = reveal(t, dur, 0.05 + i * 0.12)
            if a > 0:
                draw.text((left, y + dy), text, font=f, fill=rgba(color, a))
            y += int(f.size * 0.86)
        rule_y = y + 16
        a, dy = reveal(t, dur, 0.44)
        if a > 0:
            draw.rectangle([left, rule_y + dy, left + 180, rule_y + 9 + dy],
                           fill=rgba(BLUE, a))
        a, dy = reveal(t, dur, 0.52)
        if a > 0:
            draw.text((left, rule_y + 48 + dy), "Full tracks in the description.",
                      font=font(38, 400), fill=rgba(BODY, a))
    else:
        y = 96
        lines = [("NEW TOP 3", PAPER), ("EVERY WEEK", BLUE)]
        for i, (text, color) in enumerate(lines):
            f = fit(draw, text, 780, 104, 64)
            a, dy = reveal(t, dur, 0.05 + i * 0.14)
            if a > 0:
                draw.text((left, y + dy), text, font=f, fill=rgba(color, a))
            y += int(f.size * 0.88)
        rule_y = y + 14
        a, dy = reveal(t, dur, 0.34)
        if a > 0:
            draw.rectangle([left, rule_y + dy, left + 120, rule_y + 6 + dy],
                           fill=rgba(BLUE, a))
        a, dy = reveal(t, dur, 0.42)
        if a > 0:
            draw.text((left, rule_y + 32 + dy), "Full tracks in the description.",
                      font=font(32, 400), fill=rgba(BODY, a))
        a, dy = reveal(t, dur, 0.52)
        if a > 0:
            tracked(draw, (left, rule_y + 82 + dy), "MAINSTAY TV  ·  HERE TO STAY",
                    font(20, 700), BLUE_SOFT, 2.6, a)


def draw_track(draw, t: float, dur: float, track: dict, vertical: bool):
    w = 1080 if vertical else 1280
    if vertical:
        left = 72
        max_w = w - left * 2
        a, dy = reveal(t, dur, 0.04)
        if a > 0:
            draw.text((left - 6, 230 + dy), f"0{track['pos']}",
                      font=font(300, 900), fill=rgba(BLUE, a))

        a, dy = reveal(t, dur, 0.12)
        if a > 0:
            tracked(draw, (left, 520 + dy), "PICKED BY THE DESK",
                    font(24, 800), BLUE_SOFT, 3.2, a)

        title_y = 560
        title_font = fit(draw, track["title"], max_w, 118, 56)
        a, dy = reveal(t, dur, 0.18)
        if a > 0:
            draw.text((left - 3, title_y + dy), track["title"], font=title_font,
                      fill=rgba(PAPER, a))
        tb = draw.textbbox((left - 3, title_y), track["title"], font=title_font)
        artist_y = tb[3] + 22
        af = font(42, 400)
        lines = wrap(draw, track["artist"], af, max_w)
        a, dy = reveal(t, dur, 0.26)
        if a > 0:
            ay = artist_y + dy
            for line in lines:
                draw.text((left, ay), line, font=af, fill=rgba(BODY, a))
                ay += 52
        artist_end = artist_y + 52 * len(lines)

        rule_y = artist_end + 34
        a, dy = reveal(t, dur, 0.34)
        if a > 0:
            draw.rectangle([left, rule_y + dy, left + 180, rule_y + 9 + dy],
                           fill=rgba(BLUE, a))
        a, dy = reveal(t, dur, 0.40)
        if a > 0:
            cf = font(58, 900)
            cat_y = rule_y + 32
            draw.text((left, cat_y + dy), CATEGORY, font=cf, fill=rgba(PAPER, a))
            cb = draw.textbbox((left, cat_y), CATEGORY, font=cf)
            tracked(draw, (left, cb[3] + 20 + dy), "NEW TOP 3 EVERY WEEK",
                    font(24, 700), MUTED, 3.2, a)
    else:
        left = 64
        a, dy = reveal(t, dur, 0.04)
        if a > 0:
            draw.text((52, 150 + dy), f"0{track['pos']}",
                      font=font(250, 900), fill=rgba(BLUE, a))

        tx = 430
        max_w = w - tx - 64
        a, dy = reveal(t, dur, 0.12)
        if a > 0:
            tracked(draw, (tx, 188 + dy), "PICKED BY THE DESK",
                    font(20, 800), BLUE_SOFT, 2.6, a)

        title_y = 222
        title_font = fit(draw, track["title"], max_w, 86, 46)
        a, dy = reveal(t, dur, 0.18)
        if a > 0:
            draw.text((tx - 3, title_y + dy), track["title"], font=title_font,
                      fill=rgba(PAPER, a))
        tb = draw.textbbox((tx - 3, title_y), track["title"], font=title_font)
        artist_y = tb[3] + 14
        af = font(32, 400)
        lines = wrap(draw, track["artist"], af, max_w)
        a, dy = reveal(t, dur, 0.26)
        if a > 0:
            ay = artist_y + dy
            for line in lines:
                draw.text((tx + 3, ay), line, font=af, fill=rgba(BODY, a))
                ay += 40
        artist_end = artist_y + 40 * len(lines)

        rule_y = artist_end + 30
        a, dy = reveal(t, dur, 0.34)
        if a > 0:
            draw.rectangle([tx, rule_y + dy, tx + 120, rule_y + 6 + dy],
                           fill=rgba(BLUE, a))
        a, dy = reveal(t, dur, 0.40)
        if a > 0:
            cf = font(42, 900)
            cat_y = rule_y + 28
            draw.text((tx, cat_y + dy), CATEGORY, font=cf, fill=rgba(PAPER, a))
            cb = draw.textbbox((tx, cat_y), CATEGORY, font=cf)
            tracked(draw, (tx, cb[3] + 16 + dy), "NEW TOP 3 EVERY WEEK",
                    font(17, 700), MUTED, 2.4, a)


def render_scene(base: Image.Image, scene: dict, t: float, dur: float,
                 vertical: bool) -> Image.Image:
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    if scene["kind"] == "intro":
        draw_intro(draw, t, dur, vertical)
    elif scene["kind"] == "outro":
        draw_outro(draw, t, dur, vertical)
    else:
        draw_track(draw, t, dur, scene["track"], vertical)
    return Image.alpha_composite(base, overlay).convert("RGB")


def build_text_only(vertical: bool) -> Path:
    w, h = (1080, 1920) if vertical else (1280, 720)
    out_dir = ROOT / "Content-data" / "top3" / WEEK
    out_dir.mkdir(parents=True, exist_ok=True)
    BUILD_TEXT.mkdir(parents=True, exist_ok=True)

    suffix = "-vertical" if vertical else ""
    out = out_dir / f"top3-{WEEK}{suffix}.mp4"
    base = build_base(w, h, vertical)

    scenes = [({"kind": "intro"}, TEXT_INTRO_SECONDS)]
    for track in TRACKS:
        scenes.append(({"kind": "track", "track": track}, TEXT_TRACK_SECONDS))
    scenes.append(({"kind": "outro"}, TEXT_OUTRO_SECONDS))

    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-map", "0:v", "-map", "1:a", "-shortest",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", str(out),
    ]

    log_path = BUILD_TEXT / f"{out.stem}.ffmpeg.log"
    with log_path.open("wb") as log:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                                stdout=subprocess.DEVNULL, stderr=log)
        assert proc.stdin is not None
        try:
            for scene, dur in scenes:
                frames = int(round(dur * FPS))
                for i in range(frames):
                    frame = render_scene(base, scene, i / FPS, dur, vertical)
                    proc.stdin.write(frame.tobytes())
        finally:
            proc.stdin.close()
        code = proc.wait()

    if code != 0:
        tail = "\n".join(log_path.read_text(encoding="utf-8", errors="ignore").splitlines()[-25:])
        raise RuntimeError(f"ffmpeg failed for {out.name}:\n{tail}")

    print(f"saved {out} (text-only cards)")
    return out


# ---------------------------------------------------------------------------
# Source-excerpt pipeline
# ---------------------------------------------------------------------------

def run_ffmpeg(args: list[str]):
    r = subprocess.run(args, capture_output=True, text=True, errors="ignore")
    if r.returncode != 0:
        tail = "\n".join(r.stderr.splitlines()[-25:])
        raise RuntimeError(f"ffmpeg failed:\n{tail}")


def probe_media(path: Path) -> dict:
    """Read duration and stream presence with ffmpeg -i (no ffprobe needed)."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)],
                       capture_output=True, text=True, errors="ignore")
    text = r.stderr
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", text)
    duration = None
    if m:
        duration = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    return {
        "duration": duration,
        "has_video": bool(re.search(r"Stream #\d+:\d+.*Video:", text)),
        "has_audio": bool(re.search(r"Stream #\d+:\d+.*Audio:", text)),
    }


def preflight() -> list[str]:
    """Check every W51 source clip before rendering real excerpts."""
    issues: list[str] = []
    for track in TRACKS:
        rel = track["src"]
        path = ROOT / rel
        if not path.is_file():
            issues.append(f"missing source clip: {rel}")
            continue
        if path.stat().st_size == 0:
            issues.append(f"empty source clip: {rel}")
            continue
        info = probe_media(path)
        if info["duration"] is None:
            issues.append(f"cannot read source clip: {rel}")
            continue
        if not info["has_video"]:
            issues.append(f"no video stream: {rel}")
        if not info["has_audio"]:
            issues.append(f"no audio stream: {rel}")
        need = track["start"] + SEGMENT_SECONDS + 0.25
        if info["duration"] + 0.01 < need:
            issues.append(
                f"clip too short: {rel} has {info['duration']:.2f}s, "
                f"needs {need:.2f}s from start {track['start']}s"
            )
    return issues


def static_card_png(kind: str, vertical: bool, work: Path) -> Path:
    """Full-frame Blue on Ink intro / outro card for source-excerpt mode."""
    w, h = (1080, 1920) if vertical else (1280, 720)
    base = build_base(w, h, vertical)
    # t=1.0 with dur=100 gives every element its fully revealed state.
    frame = render_scene(base, {"kind": kind}, 1.0, 100.0, vertical)
    path = work / f"{kind}.png"
    frame.save(path)
    return path


def lower_third(track: dict, work: Path) -> Path:
    """Transparent 16:9 lower-third overlay in Blue on Ink."""
    img = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Top-left lockup tag sits on an ink plate for contrast over bright footage.
    d.rectangle([48, 36, 386, 82], fill=rgba(INK, 0.90))
    d.rectangle([62, 52, 74, 64], fill=rgba(BLUE, 1))
    tracked(d, (88, 48), "MAINSTAY  ·  WEEKLY TOP 3", font(16, 700), BLUE_SOFT, 2.0)

    title_font = fit(d, track["title"], 560, 34, 24, weight=900)
    artist_font = fit(d, track["artist"], 560, 19, 14, weight=400)
    text_w = max(d.textlength(track["title"], font=title_font),
                 d.textlength(track["artist"], font=artist_font))
    panel_w = int(min(max(text_w + 170, 420), 760))
    x, y, h = 56, 548, 120

    d.rectangle([x, y, x + panel_w, y + h], fill=rgba(INK, 0.92))
    d.rectangle([x, y, x + 8, y + h], fill=rgba(BLUE, 1))
    d.text((x + 26, y + 34), f"0{track['pos']}", font=font(36, 800),
           fill=rgba(BLUE_SOFT, 1))
    d.text((x + 112, y + 24), track["title"], font=title_font, fill=rgba(PAPER, 1))
    d.text((x + 112, y + 72), track["artist"], font=artist_font, fill=rgba(BODY, 1))

    path = work / f"lower-{track['pos']}.png"
    img.save(path)
    return path


def vertical_source_frame(track: dict, work: Path) -> Path:
    """Full 1080x1920 frame with the 16:9 excerpt slot left clear at y=490."""
    base = build_base(W_SRC, H_SRC, True)
    d = ImageDraw.Draw(base)

    d.text((66, 196), f"0{track['pos']}", font=font(150, 900), fill=rgba(BLUE, 1))

    title_y = 330
    title_font = fit(d, track["title"], 936, 92, 46)
    d.text((72, title_y), track["title"], font=title_font, fill=rgba(PAPER, 1))
    tb = d.textbbox((72, title_y), track["title"], font=title_font)
    artist_y = tb[3] + 10
    af = font(36, 400)
    ay = artist_y
    for line in wrap(d, track["artist"], af, 936):
        d.text((72, ay), line, font=af, fill=rgba(BODY, 1))
        ay += 46

    rule_y = 1132
    d.rectangle([72, rule_y, 232, rule_y + 8], fill=rgba(BLUE, 1))
    tracked(d, (72, rule_y + 28), f"{CATEGORY}  ·  {DISPLAY_WEEK}",
            font(28, 700), MUTED, 3.0)
    d.text((72, rule_y + 78), "Full tracks in the description.",
           font=font(32, 400), fill=rgba(BODY, 1))

    path = work / f"frame-{track['pos']}.png"
    base.convert("RGB").save(path)
    return path


def encode_card(png: Path, seconds: float, out: Path):
    run_ffmpeg([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-loop", "1", "-framerate", str(FPS), "-t", str(seconds), "-i", str(png),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-shortest",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", str(out),
    ])


def audio_filter() -> str:
    d = SEGMENT_SECONDS
    return (f"loudnorm=I=-14:TP=-2.5:LRA=11,"
            f"afade=t=in:st=0:d=0.5,afade=t=out:st={d - 0.5}:d=0.5")


def encode_track_landscape(track: dict, work: Path, out: Path):
    overlay = lower_third(track, work)
    d = SEGMENT_SECONDS
    vf = (
        f"[0:v]scale=1280:720:force_original_aspect_ratio=increase,"
        f"crop=1280:720,fps={FPS},format=yuv420p[base];"
        f"[base][1:v]overlay=0:0,"
        f"fade=t=in:st=0:d=0.3,fade=t=out:st={d - 0.4}:d=0.4,format=yuv420p[v]"
    )
    run_ffmpeg([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-ss", str(track["start"]), "-t", str(d), "-i", str(ROOT / track["src"]),
        "-loop", "1", "-framerate", str(FPS), "-t", str(d), "-i", str(overlay),
        "-filter_complex", vf,
        "-map", "[v]", "-map", "0:a:0", "-af", audio_filter(),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", str(out),
    ])


def encode_track_vertical(track: dict, work: Path, out: Path):
    frame = vertical_source_frame(track, work)
    d = SEGMENT_SECONDS
    vf = (
        f"[0:v]scale={W_SRC}:{SOURCE_FRAME_H}:force_original_aspect_ratio=increase,"
        f"crop={W_SRC}:{SOURCE_FRAME_H},fps={FPS},setsar=1,format=yuv420p[fg];"
        f"[1:v][fg]overlay=0:{SOURCE_FRAME_Y}:shortest=1,"
        f"fade=t=in:st=0:d=0.3,fade=t=out:st={d - 0.4}:d=0.4,format=yuv420p[v]"
    )
    run_ffmpeg([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-ss", str(track["start"]), "-t", str(d), "-i", str(ROOT / track["src"]),
        "-loop", "1", "-framerate", str(FPS), "-t", str(d), "-i", str(frame),
        "-filter_complex", vf,
        "-map", "[v]", "-map", "0:a:0", "-af", audio_filter(),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart", str(out),
    ])


def build_source(vertical: bool) -> Path:
    out_dir = ROOT / "Content-data" / "top3" / WEEK
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "-vertical" if vertical else ""
    out = out_dir / f"top3-{WEEK}{suffix}.mp4"

    work = BUILD_SOURCE / WEEK / ("vertical" if vertical else "landscape")
    work.mkdir(parents=True, exist_ok=True)

    parts: list[Path] = []
    intro_png = static_card_png("intro", vertical, work)
    intro = work / "00-intro.mp4"
    encode_card(intro_png, SOURCE_INTRO_SECONDS, intro)
    parts.append(intro)

    for i, track in enumerate(TRACKS, start=1):
        seg = work / f"{i:02d}-{track['pos']}.mp4"
        if vertical:
            encode_track_vertical(track, work, seg)
        else:
            encode_track_landscape(track, work, seg)
        parts.append(seg)

    outro_png = static_card_png("outro", vertical, work)
    outro = work / "99-outro.mp4"
    encode_card(outro_png, SOURCE_OUTRO_SECONDS, outro)
    parts.append(outro)

    listing = work / "concat.txt"
    listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    run_ffmpeg([
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", str(listing),
        "-c", "copy", "-movflags", "+faststart", str(out),
    ])
    print(f"saved {out} (source excerpts + audio)")
    return out


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Build the weekly Top 3 video.")
    parser.add_argument("--preflight", action="store_true",
                        help="check research/<id>/video.mp4 clips and exit; do not render")
    parser.add_argument("--text-only", action="store_true",
                        help="force the text-only card fallback")
    return parser.parse_args(argv)


def main(vertical: bool = False, argv=None) -> int:
    args = parse_args(argv)
    issues = preflight()

    if args.preflight:
        if issues:
            print("preflight: source-excerpt mode NOT ready")
            for issue in issues:
                print(f"preflight: {issue}")
            return 1
        print(f"preflight: source-excerpt mode ready ({len(TRACKS)}/{len(TRACKS)} clips)")
        return 0

    if args.text_only:
        print("preflight: skipped (--text-only)")
        print("render mode: text-only cards (forced)")
        build_text_only(vertical)
        return 0

    if issues:
        print("preflight: source-excerpt mode NOT ready")
        for issue in issues:
            print(f"preflight: {issue}")
        print("render mode: text-only cards (fallback)")
        build_text_only(vertical)
        return 0

    print(f"preflight: source-excerpt mode ready ({len(TRACKS)}/{len(TRACKS)} clips)")
    print("render mode: source excerpts + audio")
    build_source(vertical)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(vertical=False))
