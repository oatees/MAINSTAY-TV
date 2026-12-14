"""Render the full-length ARA Africa breakdown using the actual video clips.

Same structure and timing as render_full.py (stills version), but each section
plays the real footage from the artist's upload, muted, with the rights-cleared
track underneath. Captions are styled: Archivo 900, uppercase, blue rule,
sized to fit the frame by measuring the glyphs.

Output: song-breakdown-full-3m38.mp4 (1080x1920, 228s)

Run:  python render_motion.py
"""

from __future__ import annotations

import os
import re
import subprocess

from PIL import ImageFont

ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
RES = os.path.join(ROOT, "Content-data", "ara-africa", "research")
OUTDIR = os.path.join(ROOT, "Content-data", "ara-africa", "spotlight", "ARA-SPOTLIGHT-001")
OUT = os.path.join(OUTDIR, "song-breakdown-full-3m38.mp4")
SCRIPT = os.path.join(OUTDIR, "breakdown-script.md")
CAPDIR = os.path.join(OUTDIR, "captions")
LINES = os.path.join(CAPDIR, "motion-lines")

FFMPEG = (
    r"C:\Users\otsil\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
)
FFPROBE = FFMPEG.replace("ffmpeg.exe", "ffprobe.exe")

FONT_DIR = os.path.join(ROOT, "design", "spotlights", "ara-africa", "assets", "fonts")
F700 = os.path.join(FONT_DIR, "Archivo-700.ttf")
F900 = os.path.join(FONT_DIR, "Archivo-900.ttf")

# caption safe area (blocks bottom-align on CAP_BOTTOM)
CAP_W = 880
CAP_BAND_TOP = 950
CAP_BAND_H = 820
CAP_BOTTOM = 1700

_fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def esc(path: str) -> str:
    return path.replace("\\", "/").replace(":", "\\:")


def text_width(text: str, size: int) -> float:
    key = (F900, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(F900, size)
    return _fonts[key].getlength(text)


def frame_size(video: str) -> tuple[int, int]:
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0", video],
        capture_output=True, text=True,
    ).stdout.strip().splitlines()[0]
    w, h = out.split(",")[:2]
    return int(w), int(h)


# (start, end, video id, video/audio offset, label)
SEGMENTS = [
    (0, 24, "7H8D69ur6zg", 0, "INTRO"),
    (24, 38, "7H8D69ur6zg", 24, "01 / NOT REAL"),
    (38, 60, "7H8D69ur6zg", 38, "01 / NOT REAL"),
    (60, 92, "8PCruxdKVbw", 0, "02 / BADIMO BA MPITSA"),
    (92, 126, "ZuJvFB0yiV4", 0, "03 / BA MPATLA"),
    (126, 156, "MpjVgZt7EvU", 0, "04 / MOSETSANA"),
    (156, 186, "hAtj86ln-YY", 0, "05 / KALAHARI FREESTYLE"),
    (186, 228, "hAtj86ln-YY", 30, "OUTRO / HERE TO STAY"),
]

END_CARD = 228


def read_blocks() -> list[dict]:
    blocks: list[dict] = []
    current: dict | None = None
    with open(SCRIPT, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            match = re.match(r"^\[(\d{1,2}):(\d{2})\]\s*(.*)$", line)
            if match:
                if current:
                    blocks.append(current)
                current = {
                    "t": int(match.group(1)) * 60 + int(match.group(2)),
                    "lines": [match.group(3)] if match.group(3) else [],
                }
                continue
            if line == "---" or line.startswith("([") or not line:
                continue
            if line.startswith("#") or line.startswith("**"):
                continue
            if current is not None:
                current["lines"].append(line)
    if current:
        blocks.append(current)
    return blocks


def wrap(text: str, width: int) -> list[str]:
    out, line = [], ""
    for word in text.split():
        if len(line) + len(word) + 1 > width and line:
            out.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    if line:
        out.append(line)
    return out


def clean(text: str) -> str:
    for bad, good in [
        ("\u2014", "-"), ("\u2013", "-"), ("\u2019", "'"), ("\u2018", "'"),
        ("\u201c", '"'), ("\u201d", '"'), ("\u2026", "..."), ("\u00a0", " "),
    ]:
        text = text.replace(bad, good)
    return text.replace("%", "")


def _fit(text: str, sizes: tuple[int, ...]) -> tuple[int, int, list[str]] | None:
    """Largest size in `sizes` whose wrapped lines fit the caption safe area."""
    for size in sizes:
        chars = max(12, int(CAP_W / (0.58 * size)))
        for _ in range(60):
            lines = wrap(text, chars)
            widest = max(text_width(line, size) for line in lines)
            if widest <= CAP_W or chars <= 12:
                break
            chars -= 1
        lead = int(round(size * 1.32))
        if len(lines) * lead <= CAP_BAND_H and widest <= CAP_W:
            return size, lead, lines
    return None


def layout(text: str) -> tuple[int, int, list[str]]:
    body = _fit(text, (56, 52, 48, 44, 40, 36, 32, 28))
    if body is None:
        return 28, 37, wrap(text, 30)
    if len(body[2]) <= 2:
        # short beat: let it read as a display line on the same baseline
        display = _fit(text, (72, 68, 64))
        if display is not None and len(display[2]) <= 2:
            return display
    return body


def main() -> None:
    os.makedirs(LINES, exist_ok=True)
    blocks = read_blocks()
    if not blocks:
        raise SystemExit("no [m:ss] blocks found in the script")
    times = [b["t"] for b in blocks] + [END_CARD]

    laid_out = []
    for i, block in enumerate(blocks):
        body = clean(" ".join(block["lines"])).upper()
        size, lead, lines = layout(body)
        laid_out.append((size, lead, lines))
        for j, text in enumerate(lines):
            with open(os.path.join(LINES, f"b{i:02d}_{j:02d}.txt"), "w", encoding="utf-8") as fh:
                fh.write(text)

    seg_paths = []
    for si, (start, end, vid, offset, label) in enumerate(SEGMENTS):
        seg = os.path.join(OUTDIR, f"motion-seg-{si}.mp4")
        seg_paths.append(seg)
        video = os.path.join(RES, vid, "video.mkv")
        audio = os.path.join(RES, vid, "audio.m4a")
        dur = end - start

        draw = [
            f"drawtext=fontfile='{esc(F700)}':text='MAINSTAY TV':fontcolor=white:fontsize=26:x=110:y=108:alpha='if(lt(t,0.1),0,min((t-0.1)/0.3,1))'",
            "drawbox=x=76:y=110:w=16:h=16:color=0x2563eb@1:t=fill",
            f"drawtext=fontfile='{esc(F700)}':text='{label}':fontcolor=0xcbd5e1:fontsize=22:x=w-tw-76:y=110",
            f"drawtext=fontfile='{esc(F700)}':text='ARA AFRICA':fontcolor=0x94a3b8:fontsize=18:x=76:y=1806",
            f"drawtext=fontfile='{esc(F700)}':text='SPOTLIGHT 001':fontcolor=0x94a3b8:fontsize=18:x=w-tw-76:y=1806",
        ]
        for bi, block in enumerate(blocks):
            if start <= block["t"] < end:
                rel = block["t"] - start
                rel_end = times[bi + 1] - start
                size, lead, lines = laid_out[bi]
                n = len(lines)
                top = max(CAP_BAND_TOP, CAP_BOTTOM - n * lead)
                draw.append(
                    f"drawbox=x=72:y={top - 6}:w=6:h={n * lead - 10}:"
                    f"color=0x2563eb@1:t=fill:enable='between(t,{rel},{rel_end - 0.05:.2f})'"
                )
                for j in range(n):
                    cap_file = esc(os.path.join(LINES, f"b{bi:02d}_{j:02d}.txt"))
                    draw.append(
                        f"drawtext=fontfile='{esc(F900)}':textfile='{cap_file}':"
                        f"fontcolor=white:fontsize={size}:x=96:y={top + j * lead}:"
                        f"enable='between(t,{rel},{rel_end - 0.05:.2f})':"
                        f"alpha='if(lt(t,{rel}),0,min((t-{rel})/0.25,1))'"
                    )

        source_w, source_h = frame_size(video)
        if source_w / source_h >= 1.7:
            # 16:9 upload: keep the whole frame so titles are never sliced
            shown_h = round(1080 * source_h / source_w)
            fg = "scale=1080:-2,setsar=1"
            oy = 200
        else:
            # cinematic 2.35: fill the 1080x720 band
            shown_h = 720
            fg = "scale=-2:720,crop=1080:720,setsar=1"
            oy = 200
        media_bottom = oy + shown_h

        fc = (
            f"[0:v]{fg}[fg];"
            "[0:v]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,"
            "gblur=sigma=10,scale=1080:1920:flags=bicubic,"
            "eq=brightness=-0.30:saturation=0.75[bg];"
            f"[bg][fg]overlay=0:{oy},format=rgba,"
            "drawbox=x=0:y=0:w=iw:h=200:color=0x0b1220@0.94:t=fill,"
            f"drawbox=x=0:y={media_bottom - 2}:w=iw:h=2:color=white@0.16:t=fill,"
            f"drawbox=x=0:y={media_bottom}:w=iw:h=ih-{media_bottom}:color=0x0b1220@0.92:t=fill,"
            "drawbox=x=76:y=h-70:w=928:h=4:color=white@0.25:t=fill,"
            + ",".join(draw)
            + ",format=yuv420p"
        )

        cmd = [
            FFMPEG, "-y",
            "-ss", str(offset), "-t", str(dur), "-i", video,
            "-ss", str(offset), "-i", audio,
            "-filter_complex", fc,
            "-map", "0:v", "-map", "1:a",
            "-t", str(dur), "-r", "30",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-shortest",
            seg,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        print(si, dur, proc.returncode, flush=True)
        if proc.returncode != 0:
            print(proc.stderr[-500:])
            raise SystemExit(1)

    list_file = os.path.join(OUTDIR, "motion-segs.txt")
    with open(list_file, "w", encoding="utf-8") as fh:
        for path in seg_paths:
            fh.write(f"file '{path}'\n")

    proc = subprocess.run(
        [FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", list_file,
         "-c", "copy", "-movflags", "+faststart", OUT],
        capture_output=True, text=True,
    )
    print("concat", proc.returncode, flush=True)
    if proc.returncode != 0:
        print(proc.stderr[-500:])
        raise SystemExit(1)

    print("ok", os.path.getsize(OUT), flush=True)
    for path in seg_paths:
        try:
            os.remove(path)
        except OSError:
            pass
    os.remove(list_file)


if __name__ == "__main__":
    main()
