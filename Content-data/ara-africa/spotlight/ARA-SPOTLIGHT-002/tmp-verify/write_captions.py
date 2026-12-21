"""Emit per-song captions.txt for ARA-SPOTLIGHT-002 from build/schedule.json."""
import json
import os

ROOT = r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV"
PKG = os.path.join(ROOT, "Content-data", "ara-africa", "spotlight", "ARA-SPOTLIGHT-002")
SCHED = json.load(open(os.path.join(PKG, "build", "schedule.json"), encoding="utf-8"))

SECTIONS = [
    ("01-hAtj86ln-YY", "Kalahari Freestyle (Audio Visual)", 0.0, 82.0),
    ("02-MpjVgZt7EvU", "Mosetsana (Official Performance Video)", 82.0, 139.0),
    ("03-8PCruxdKVbw", "Badimo Ba Mpitsa (Intro) Lyric Visualizer", 139.0, 218.0),
]


def mmss(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:05.2f}"


for folder, title, t0, t1 in SECTIONS:
    cards = [c for c in SCHED if t0 - 1e-6 <= c["t0"] < t1 - 1e-6]
    lines = [f"# Spotlight 002 captions - {title}", ""]
    lines.append(f"On-screen caption cards from the rendered spotlight ({mmss(t0)}-{mmss(t1)}, "
                 f"{len(cards)} cards, Archivo 900 uppercase, paper #F6F8FC on ink #0B1220, "
                 "blue #3B8CFF highlight spans). Source: build/schedule.json.")
    lines.append("")
    for c in cards:
        text = c["text"].replace("{", "").replace("}", "")
        lines.append(f"[{mmss(c['t0'])}] {text}")
    if folder.startswith("03-"):
        lines += ["", "# Verdict + outro (after the third song, 3:10-3:43.5)"]
        for c in SCHED:
            if c["t0"] >= t1 - 1e-6:
                text = c["text"].replace("{", "").replace("}", "")
                lines.append(f"[{mmss(c['t0'])}] {text}")
        lines += [
            "",
            "End card (3:38-3:43.5): 3 SONGS. / 3 WORLDS. - 01 Kalahari Freestyle / 02 Mosetsana /",
            "03 Badimo Ba Mpitsa - ONE ARTIST WHO'S HERE TO STAY. - MAINSTAY. NEW MUSIC, WITH CONTEXT.",
        ]
    lines += ["", "# Hashtags", "#MainStay #ARAAfrica #SouthAfricanMusic #NewMusic #Spotlight"]
    path = os.path.join(PKG, folder, "captions.txt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print(path, len(cards), "cards")
