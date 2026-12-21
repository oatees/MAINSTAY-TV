"""Prepare caption material for ARA-SPOTLIGHT-002 from build/schedule.json.

Outputs (Content-data/ara-africa/spotlight/ARA-SPOTLIGHT-002/captions/):
  spotlight-002.srt   timed subtitles for the final 3:43.5 cut
  spotlight-002.vtt   same, WebVTT
  post-caption.md     posting caption copy (title, description, hashtags, per platform)
"""
import json
import os

ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
PKG = os.path.join(ROOT, "Content-data", "ara-africa", "spotlight", "ARA-SPOTLIGHT-002")
SCHED = json.load(open(os.path.join(PKG, "build", "schedule.json"), encoding="utf-8"))
OUT = os.path.join(PKG, "captions")
os.makedirs(OUT, exist_ok=True)

MAX_W = 42  # subtitle line width


def plain(text: str) -> str:
    return text.replace("{", "").replace("}", "")


def wrap2(text: str) -> list[str]:
    """Balanced 1-2 line wrap for a subtitle cue."""
    words = text.split()
    if len(" ".join(words)) <= MAX_W:
        return [" ".join(words)]
    best, best_cost = None, None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        cost = max(len(a), len(b)) + (0 if len(a) <= MAX_W and len(b) <= MAX_W else 60)
        if best_cost is None or cost < best_cost:
            best, best_cost = [a, b], cost
    if best and max(len(x) for x in best) <= MAX_W:
        return best
    # fall back to greedy lines of MAX_W
    lines, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) > MAX_W:
            lines.append(" ".join(cur))
            cur = [w]
        else:
            cur.append(w)
    lines.append(" ".join(cur))
    return lines


def stamp(t: float, sep: str) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


cues = []
for c in SCHED:
    lines = wrap2(plain(c["text"]))
    cues.append((c["t0"], c["t1"], lines))

srt = []
for i, (t0, t1, lines) in enumerate(cues, 1):
    srt.append(f"{i}\n{stamp(t0, ',')} --> {stamp(t1, ',')}\n" + "\n".join(lines) + "\n")
open(os.path.join(OUT, "spotlight-002.srt"), "w", encoding="utf-8", newline="\n").write("\n".join(srt))

vtt = ["WEBVTT", ""]
for i, (t0, t1, lines) in enumerate(cues, 1):
    vtt.append(f"{i}\n{stamp(t0, '.')} --> {stamp(t1, '.')}\n" + "\n".join(lines) + "\n")
open(os.path.join(OUT, "spotlight-002.vtt"), "w", encoding="utf-8", newline="\n").write("\n".join(vtt))

print(f"wrote {len(cues)} cues")
print("longest line:", max(len(l) for _, _, ls in cues for l in ls))
