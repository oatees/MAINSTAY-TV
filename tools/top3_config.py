"""Single source of truth for the current weekly Top 3 episode.

Edit WEEK, DISPLAY_WEEK, CATEGORY and TRACKS here once; every Top 3 script
(thumbnail, social graphics, video) reads from this module.

TRACKS is in editor-supplied order: 01 is rank 1. Each entry:
    pos     countdown position (1 = number one)
    title   song title
    artist  artist line shown under the title
    src     research/<video-id>/video.mp4 used by the video pipeline
    start   excerpt start in seconds used by the video pipeline
"""
from __future__ import annotations

WEEK = "2026-W51"
DISPLAY_WEEK = "WEEK 51"
CATEGORY = "SA HIP-HOP"

TRACKS = [
    dict(pos=1, title="Crash Out Like Ye", artist="Gino Luka",
         src="research/bSFHXYu2Rnk/video.mp4", start=0),
    dict(pos=2, title="Time O’clock", artist="MACK.",
         src="research/31NhhaS12DU/video.mp4", start=0),
    dict(pos=3, title="Deep In My Heart", artist="ZIS & The Curator",
         src="research/cxVWKLM7QjA/video.mp4", start=12),
]

# (title, artist) rows in editor-supplied order, for the card layouts.
TRACK_ROWS = [(t["title"], t["artist"]) for t in TRACKS]

# Countdown order (3 -> 2 -> 1) for the video.
COUNTDOWN = sorted(TRACKS, key=lambda t: t["pos"], reverse=True)
