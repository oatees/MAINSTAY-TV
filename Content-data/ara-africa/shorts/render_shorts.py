"""Render the four ARA AFRICA artist-spotlight shorts (local files only).

Adapted from spotlight/ARA-SPOTLIGHT-001/render_motion.py:
- Archivo 900 uppercase captions, signal-blue rule, bottom-aligned y=1700
- blurred backdrop + 16:9 foreground band at oy=200, 1080x1920
- each segment takes video and audio from its own source window
  (video_offset / audio_offset) — lips always synced where a face shows,
  continuous audio bed where the shot has no lips
- caption blocks may span segments; each segment renders its own slice

Run:  python render_shorts.py <reel|all>
  reel: 3-songs-3-moods-45s | kalahari-freestyle-45s | mosetsana-45s |
        badimo-ba-mpitsa-45s
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys

from PIL import ImageFont

ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
SHORTS = os.path.join(ROOT, "Content-data", "ara-africa", "shorts")
RES = os.path.join(ROOT, "Content-data", "ara-africa", "research")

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

# Palette per surface. "lime" is the Artist Spotlight exception recorded in
# DESIGN.md (approved 2026-12-22); "blue" is the legacy default these shorts
# were first rendered in. Values are ffmpeg colour strings.
PALETTES = {
    "blue": {
        "accent": "0x2563eb",
        "paper": "white",
        "soft": "0xcbd5e1",
        "muted": "0x94a3b8",
        "ink": "0x0b1220",
    },
    "lime": {
        "accent": "0xC6FF3A",
        "paper": "0xF6F8F0",
        "soft": "0xD6FF82",
        "muted": "0x828E78",
        "ink": "0x0D0F0C",
    },
}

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


# reel -> segments: (start, end, source id, video offset, audio offset, label)
# audio offset == video offset wherever the shot shows lips (identity);
# lip-free shots ride a continuous audio bed (see segment-plan.md).
REELS: dict[str, dict] = {
    "3-songs-3-moods-45s": {
        "end": 58,
        "segments": [
            (0, 11, "MpjVgZt7EvU", 0, 0, "MOSETSANA"),
            (11, 17, "hAtj86ln-YY", 0, 0, "KALAHARI FREESTALE"),
            (17, 22, "hAtj86ln-YY", 12, 12, "KALAHARI FREESTALE"),
            (22, 26, "MpjVgZt7EvU", 11, 11, "MOSETSANA"),
            (26, 38, "MpjVgZt7EvU", 16, 16, "MOSETSANA"),
            (38, 44, "8PCruxdKVbw", 2, 2, "BADIMO BA MPITSA"),
            (44, 53, "8PCruxdKVbw", 8, 8, "BADIMO BA MPITSA"),
            (53, 58, "MpjVgZt7EvU", 155, 155, "MOSETSANA"),
        ],
    },
    "kalahari-freestyle-45s": {
        "end": 35,
        "segments": [
            (0, 6, "hAtj86ln-YY", 0, 2, "KALAHARI FREESTALE"),
            (6, 10, "hAtj86ln-YY", 19, 8, "KALAHARI FREESTALE"),
            (10, 16, "hAtj86ln-YY", 12, 12, "KALAHARI FREESTALE"),
            (16, 21, "hAtj86ln-YY", 90, 18, "KALAHARI FREESTALE"),
            (21, 25, "hAtj86ln-YY", 52, 23, "KALAHARI FREESTALE"),
            (25, 30, "hAtj86ln-YY", 76, 27, "KALAHARI FREESTALE"),
            (30, 35, "hAtj86ln-YY", 84, 84, "KALAHARI FREESTALE"),
        ],
    },
    "mosetsana-45s": {
        "end": 41,
        "segments": [
            (0, 2, "MpjVgZt7EvU", 0, 0, "MOSETSANA"),
            (2, 8, "MpjVgZt7EvU", 40, 40, "MOSETSANA"),
            (8, 13, "MpjVgZt7EvU", 46, 46, "MOSETSANA"),
            (13, 18, "MpjVgZt7EvU", 10, 10, "MOSETSANA"),
            (18, 22, "MpjVgZt7EvU", 16, 16, "MOSETSANA"),
            (22, 26, "MpjVgZt7EvU", 20, 20, "MOSETSANA"),
            (26, 30, "MpjVgZt7EvU", 30, 30, "MOSETSANA"),
            (30, 36, "MpjVgZt7EvU", 62, 62, "MOSETSANA"),
            (36, 39, "MpjVgZt7EvU", 146, 146, "MOSETSANA"),
            (39, 41, "MpjVgZt7EvU", 155, 155, "MOSETSANA"),
        ],
    },
    "badimo-ba-mpitsa-45s": {
        "end": 40,
        "segments": [
            (0, 35, "8PCruxdKVbw", 2, 2, "BADIMO BA MPITSA"),
            (35, 40, "8PCruxdKVbw", 106, 106, "BADIMO BA MPITSA"),
        ],
    },
}


def read_blocks(script_path: str) -> list[dict]:
    """Parse [m:ss] caption blocks from between the first and second `---`.

    Strips the `(first frame: ...)` parenthetical after a beat marker and
    stops before the editor-notes section (second `---`).
    """
    blocks: list[dict] = []
    current: dict | None = None
    seen_first_sep = False
    with open(script_path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if line == "---":
                if seen_first_sep:
                    break
                seen_first_sep = True
                continue
            if not seen_first_sep:
                continue
            match = re.match(r"^\[(\d{1,2}):(\d{2})\]\s*(.*)$", line)
            if match:
                if current:
                    blocks.append(current)
                text = re.sub(r"\s*\(first frame:[^)]*\)", "", match.group(3)).strip()
                current = {
                    "t": int(match.group(1)) * 60 + int(match.group(2)),
                    "lines": [text] if text else [],
                }
                continue
            if not line or line.startswith("#") or line.startswith("**") or line.startswith("(["):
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
        widest = 0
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


def render_reel(name: str, suffix: str = "", palette: str = "blue") -> None:
    P = PALETTES[palette]
    cfg = REELS[name]
    reel_dir = os.path.join(SHORTS, name)
    script_path = os.path.join(reel_dir, "script.md")
    out_path = os.path.join(reel_dir, f"{name}{suffix}.mp4")
    cap_dir = os.path.join(reel_dir, "tmp-caps")
    tmp_dir = os.path.join(reel_dir, "tmp-render")
    end_card = cfg["end"]

    blocks = read_blocks(script_path)
    if not blocks:
        raise SystemExit(f"{name}: no [m:ss] blocks found in {script_path}")
    times = [b["t"] for b in blocks] + [end_card]

    os.makedirs(cap_dir, exist_ok=True)
    if os.path.isdir(tmp_dir):
        shutil.rmtree(tmp_dir)
    os.makedirs(tmp_dir)

    laid_out = []
    for i, block in enumerate(blocks):
        body = clean(" ".join(block["lines"])).upper()
        size, lead, lines = layout(body)
        laid_out.append((size, lead, lines))
        for j, text in enumerate(lines):
            with open(os.path.join(cap_dir, f"b{i:02d}_{j:02d}.txt"), "w", encoding="utf-8") as fh:
                fh.write(text)

    segments = cfg["segments"]
    seg_paths = []
    for si, (start, end, vid, voff, aoff, label) in enumerate(segments):
        seg = os.path.join(tmp_dir, f"seg-{si:02d}.mp4")
        seg_paths.append(seg)
        video = os.path.join(RES, vid, "video.mkv")
        audio = os.path.join(RES, vid, "audio.m4a")
        dur = end - start
        is_first = si == 0
        is_last = si == len(segments) - 1

        draw = [
            f"drawtext=fontfile='{esc(F700)}':text='MAINSTAY TV':fontcolor={P['paper']}:fontsize=26:x=110:y=108:alpha='if(lt(t,0.1),0,min((t-0.1)/0.3,1))'",
            f"drawbox=x=76:y=110:w=16:h=16:color={P['accent']}@1:t=fill",
            f"drawtext=fontfile='{esc(F700)}':text='{label}':fontcolor={P['soft']}:fontsize=22:x=w-tw-76:y=110",
            f"drawtext=fontfile='{esc(F700)}':text='ARA AFRICA':fontcolor={P['muted']}:fontsize=18:x=76:y=1806",
            f"drawtext=fontfile='{esc(F700)}':text='NEW MUSIC, WITH CONTEXT':fontcolor={P['muted']}:fontsize=18:x=w-tw-76:y=1806",
        ]
        # caption blocks may span segments: render this segment's slice only
        for bi, block in enumerate(blocks):
            vis_s = max(block["t"], start)
            vis_e = min(times[bi + 1], end)
            if vis_s >= vis_e:
                continue
            rel_s = vis_s - start
            rel_e = vis_e - start
            enable = f"between(t,{rel_s:.2f},{max(rel_e - 0.05, rel_s + 0.01):.2f})"
            if block["t"] >= start:
                alpha = f"if(lt(t,{rel_s:.2f}),0,min((t-{rel_s:.2f})/0.25,1))"
            else:
                alpha = "1"
            size, lead, lines = laid_out[bi]
            n = len(lines)
            top = max(CAP_BAND_TOP, CAP_BOTTOM - n * lead)
            draw.append(
                f"drawbox=x=72:y={top - 6}:w=6:h={n * lead - 10}:"
                f"color={P['accent']}@1:t=fill:enable='{enable}'"
            )
            for j in range(n):
                cap_file = esc(os.path.join(cap_dir, f"b{bi:02d}_{j:02d}.txt"))
                draw.append(
                    f"drawtext=fontfile='{esc(F900)}':textfile='{cap_file}':"
                    f"fontcolor={P['paper']}:fontsize={size}:x=96:y={top + j * lead}:"
                    f"enable='{enable}':alpha='{alpha}'"
                )

        source_w, source_h = frame_size(video)
        if source_w / source_h >= 1.7:
            # 16:9 upload: keep the whole frame so titles are never sliced
            shown_h = 1080 * source_h // source_w
            if shown_h % 2:
                shown_h += 1
            fg = "scale=1080:-2,setsar=1"
        else:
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
            f"drawbox=x=0:y=0:w=iw:h=200:color={P['ink']}@0.94:t=fill,"
            f"drawbox=x=0:y={media_bottom - 2}:w=iw:h=2:color={P['paper']}@0.16:t=fill,"
            f"drawbox=x=0:y={media_bottom}:w=iw:h=ih-{media_bottom}:color={P['ink']}@0.92:t=fill,"
            f"drawbox=x=76:y=h-70:w=928:h=4:color={P['paper']}@0.25:t=fill,"
            + ",".join(draw)
            + ",format=yuv420p[v]"
        )

        audio_filters = []
        if is_first:
            audio_filters.append("afade=t=in:st=0:d=0.2")
        if is_last:
            audio_filters.append(f"afade=t=out:st={dur - 0.5:.2f}:d=0.5")
        if audio_filters:
            fc += f";[1:a]{','.join(audio_filters)}[a]"
            audio_map = "[a]"
        else:
            audio_map = "1:a"

        cmd = [
            FFMPEG, "-y",
            "-ss", str(voff), "-t", str(dur), "-i", video,
            "-ss", str(aoff), "-i", audio,
            "-filter_complex", fc,
            "-map", "[v]", "-map", audio_map,
            "-t", str(dur), "-r", "30",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-shortest",
            seg,
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        print(f"  seg {si:02d} [{start:>2}-{end:>2}] {vid} v{voff}/a{aoff} -> {proc.returncode}", flush=True)
        if proc.returncode != 0:
            print(proc.stderr[-800:])
            raise SystemExit(1)

    list_file = os.path.join(tmp_dir, "segs.txt")
    with open(list_file, "w", encoding="utf-8") as fh:
        for path in seg_paths:
            fh.write(f"file '{path}'\n")

    proc = subprocess.run(
        [FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", list_file,
         "-c", "copy", "-movflags", "+faststart", out_path],
        capture_output=True, text=True,
    )
    print("  concat", proc.returncode, flush=True)
    if proc.returncode != 0:
        print(proc.stderr[-500:])
        raise SystemExit(1)

    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"ok {out_path} ({os.path.getsize(out_path)} bytes)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Render ARA AFRICA artist-spotlight shorts.")
    ap.add_argument("reel", nargs="?", default="all",
                    help="reel name or 'all' (3-songs-3-moods-45s | kalahari-freestyle-45s | mosetsana-45s | badimo-ba-mpitsa-45s)")
    ap.add_argument("--suffix", default="",
                    help="suffix appended to the output filename so existing {name}.mp4 outputs are not overwritten")
    ap.add_argument("--palette", choices=["blue", "lime"], default="blue",
                    help="blue (default) or lime (Artist Spotlight exception, DESIGN.md)")
    args = ap.parse_args()

    target = args.reel
    names = list(REELS) if target == "all" else [target]
    for name in names:
        if name not in REELS:
            raise SystemExit(f"unknown reel: {name} (choose from {', '.join(REELS)} or 'all')")
        print(name, flush=True)
        render_reel(name, args.suffix, args.palette)


if __name__ == "__main__":
    main()
