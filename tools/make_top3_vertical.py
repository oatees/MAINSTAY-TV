"""Build the weekly Top 3 vertical video (9:16).

The source-excerpt pipeline, preflight check, and text-only fallback are shared
with tools/make_top3_video.py. Run:

    python3 tools/make_top3_vertical.py                 # render (source or fallback)
    python3 tools/make_top3_vertical.py --preflight     # check clips only
    python3 tools/make_top3_vertical.py --text-only     # force text-only cards

Output: Content-data/top3/<WEEK>/top3-<WEEK>-vertical.mp4
"""
from __future__ import annotations

from make_top3_video import main


if __name__ == "__main__":
    raise SystemExit(main(vertical=True))
