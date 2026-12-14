"""Render the full-length ARA Africa breakdown video from breakdown-script.md.

Captions are generated from the script's [m:ss] blocks, so the video always
matches the script. Audio beds are the artist's own uploads (rights confirmed
by ARA AFRICA in chat). Output: song-breakdown-full-3m38.mp4 (1080x1920).

Run:  python render_full.py
"""

from __future__ import annotations

import os
import re
import subprocess

ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
RES = os.path.join(ROOT, "Content-data", "ara-africa", "research")
OUTDIR = os.path.join(ROOT, "Content-data", "ara-africa", "spotlight", "ARA-SPOTLIGHT-001")
OUT = os.path.join(OUTDIR, "song-breakdown-full-3m38.mp4")
SCRIPT = os.path.join(OUTDIR, "breakdown-script.md")
CAPDIR = os.path.join(OUTDIR, "captions")

FFMPEG = (
    r"C:\Users\otsil\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
)

FONT_DIR = os.path.join(ROOT, "design", "spotlights", "ara-africa", "assets", "fonts")
F700 = os.path.join(FONT_DIR, "Archivo-700.ttf")
F400 = os.path.join(FONT_DIR, "Archivo-400.ttf")
F900 = os.path.join(FONT_DIR, "Archivo-900.ttf")


def esc(path: str) -> str:
    """Escape a Windows path for ffmpeg filter arguments."""
    return path.replace("\\", "/").replace(":", "\\:")


# (start, end, video id, still file, audio start, label)
SEGMENTS = [
    (0, 24, "7H8D69ur6zg", "still.jpg", 0, "INTRO"),
    (24, 38, "7H8D69ur6zg", "still.jpg", 24, "01 / NOT REAL"),
    (38, 60, "7H8D69ur6zg", "still-interior-crop.jpg", 38, "01 / NOT REAL"),
    (60, 92, "8PCruxdKVbw", "still.jpg", 0, "02 / BADIMO BA MPITSA"),
    (92, 126, "ZuJvFB0yiV4", "still.jpg", 0, "03 / BA MPATLA"),
    (126, 156, "MpjVgZt7EvU", "still.jpg", 0, "04 / MOSETSANA"),
    (156, 186, "hAtj86ln-YY", "still.jpg", 0, "05 / KALAHARI FREESTYLE"),
    (186, 228, "hAtj86ln-YY", "still.jpg", 30, "OUTRO / HERE TO STAY"),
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


def wrap(text: str, width: int = 30) -> list[str]:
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
        ("\u2014", "-"),
        ("\u2013", "-"),
        ("\u2019", "'"),
        ("\u2018", "'"),
        ("\u201c", '"'),
        ("\u201d", '"'),
        ("\u2026", "..."),
        ("\u00a0", " "),
    ]:
        text = text.replace(bad, good)
    return text.replace("%", "")


def main() -> None:
    os.makedirs(CAPDIR, exist_ok=True)
    blocks = read_blocks()
    if not blocks:
        raise SystemExit("no [m:ss] blocks found in the script")
    times = [b["t"] for b in blocks] + [END_CARD]

    lines_dir = os.path.join(CAPDIR, "lines")
    os.makedirs(lines_dir, exist_ok=True)
    for i, block in enumerate(blocks):
        body = clean(" ".join(block["lines"]))
        lines = wrap(body, width=32)
        with open(os.path.join(CAPDIR, f"block_{i:02d}.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        # one file per line: drawtext's own line height is too tall to trust
        for j, text in enumerate(lines):
            with open(os.path.join(lines_dir, f"b{i:02d}_{j:02d}.txt"), "w", encoding="utf-8") as fh:
                fh.write(text)

    seg_paths = []
    for si, (start, end, vid, still, audio_start, label) in enumerate(SEGMENTS):
        seg = os.path.join(OUTDIR, f"full-seg-{si}.mp4")
        seg_paths.append(seg)
        img = os.path.join(RES, vid, still)
        aud = os.path.join(RES, vid, "audio.m4a")

        draw = [
            f"drawtext=fontfile='{esc(F700)}':text='MAINSTAY TV':fontcolor=white:fontsize=26:x=110:y=110:alpha='if(lt(t,0.1),0,min((t-0.1)/0.3,1))'",
            "drawbox=x=76:y=108:w=16:h=16:color=0x2563eb@1:t=fill",
            f"drawtext=fontfile='{esc(F700)}':text='{label}':fontcolor=0xcbd5e1:fontsize=22:x=w-tw-76:y=112",
        ]
        for bi, block in enumerate(blocks):
            if start <= block["t"] < end:
                rel = block["t"] - start
                rel_end = times[bi + 1] - start
                body = clean(" ".join(block["lines"]))
                lines = wrap(body, width=32)
                n = len(lines)
                font = 38 if n <= 8 else 34
                lead = font + 14
                top = 960 + max(0, (820 - n * lead) // 2)
                for j in range(n):
                    cap_file = esc(os.path.join(lines_dir, f"b{bi:02d}_{j:02d}.txt"))
                    draw.append(
                        f"drawtext=fontfile='{esc(F400)}':textfile='{cap_file}':"
                        f"fontcolor=white:fontsize={font}:x=76:y={top + j * lead}:"
                        f"enable='between(t,{rel},{rel_end})':"
                        f"alpha='if(lt(t,{rel}),0,min((t-{rel})/0.25,1))'"
                    )

        vf = (
            "scale=-1:720,crop=1080:720,pad=1080:1920:0:200:color=0x0b1220,format=rgba,"
            "drawbox=x=0:y=0:w=iw:h=ih:color=0x111827@0.26:t=fill,"
            "drawbox=x=0:y=0:w=iw:h=200:color=0x0b1220@0.85:t=fill,"
            "drawbox=x=0:y=920:w=iw:h=ih-920:color=0x0b1220@0.94:t=fill,"
            "drawbox=x=76:y=h-70:w=928:h=4:color=white@0.25:t=fill,"
            + ",".join(draw)
            + ",format=yuv420p"
        )

        dur = end - start
        cmd = [
            FFMPEG, "-y",
            "-loop", "1", "-i", img,
            "-ss", str(audio_start), "-i", aud,
            "-vf", vf,
            "-map", "0:v", "-map", "1:a",
            "-t", str(dur), "-r", "30",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-shortest",
            seg,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        print(si, dur, proc.returncode, flush=True)
        if proc.returncode != 0:
            print(proc.stderr[-400:])
            raise SystemExit(1)

    list_file = os.path.join(OUTDIR, "full-segs.txt")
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
        print(proc.stderr[-400:])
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
