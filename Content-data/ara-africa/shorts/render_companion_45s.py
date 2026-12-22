"""Render the three ARA AFRICA companion shorts at exactly 45 s (local only).

Reuses render_shorts.py (same caption system, same verified source windows)
but extends each reel's locked segment plan to 45 s using windows already
verified in segment-plan.md:

- kalahari-freestyle: + aerial (K 52-57) + CRT with figure (K 90-95)
- mosetsana:          last sunset window runs to M 2:35-2:41
- badimo-ba-mpitsa:   title box window runs to B 1:46-1:56

The final caption of each script holds over the extension (it is the brand
sign-off line), and the existing audio fade-out closes it. Nothing is
overwritten: outputs carry the -v45 suffix.

Run:  python render_companion_45s.py
"""

from __future__ import annotations

import argparse

import render_shorts as rs

TARGET = 45

# reel -> (new end, replacement for the last segment or None, extra segments)
PATCHES = {
    "kalahari-freestyle-45s": {
        "end": TARGET,
        "extras": [
            (35, 40, "hAtj86ln-YY", 52, 52, "KALAHARI FREESTALE"),
            (40, 45, "hAtj86ln-YY", 90, 90, "KALAHARI FREESTALE"),
        ],
    },
    "mosetsana-45s": {
        "end": TARGET,
        "last": (39, 45, "MpjVgZt7EvU", 155, 155, "MOSETSANA"),
    },
    "badimo-ba-mpitsa-45s": {
        "end": TARGET,
        "last": (35, 45, "8PCruxdKVbw", 106, 106, "BADIMO BA MPITSA"),
    },
}


def main() -> None:
    ap = argparse.ArgumentParser(description="Render the three ARA AFRICA companion shorts at exactly 45 s.")
    ap.add_argument("--palette", choices=["blue", "lime"], default="blue",
                    help="blue (default) or lime (Artist Spotlight exception, DESIGN.md)")
    ap.add_argument("--suffix", default="", help="appended after -v45 so existing outputs are not overwritten")
    args = ap.parse_args()
    for name, patch in PATCHES.items():
        cfg = rs.REELS[name]
        segments = list(cfg["segments"])
        if "last" in patch:
            segments[-1] = patch["last"]
        segments.extend(patch.get("extras", []))
        total = segments[-1][1]
        if total != patch["end"]:
            raise SystemExit(f"{name}: segments end at {total}, expected {patch['end']}")
        cfg["segments"] = segments
        cfg["end"] = patch["end"]
        print(name, flush=True)
        rs.render_reel(name, "-v45" + args.suffix, args.palette)
        print(f"{name}: 45 s plan locked", flush=True)


if __name__ == "__main__":
    main()
