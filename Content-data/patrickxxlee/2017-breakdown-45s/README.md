# PatricKxxLee — "2017" · 45s breakdown

A 45-second vertical song breakdown: four quoted lines from "2017", burned-in
lyric captions, a curatorial VO, and an instrumental bed. The VO is recorded by
the editor in Canva; the guide cut is built and waiting for that recording.

## Files

| File | What it is |
|---|---|
| `2017-45s-guide.mp4` | 1080×1920, 25 fps, 45.0s. Lyrics burned in, four song quotes, bed, silent VO lane. Record the VO against this. |
| `script.md` | VO script with timings, on-screen lyrics, edit map, audio map, proof notes. |
| `vo-script.txt` | Clean read, no timings. |
| `vo-recording-guide.md` | Canva recording and handover steps. |
| `build.py` | Renderer. `python build.py` writes the guide; `python build.py --vo <file>` writes `2017-45s.mp4` with the VO mixed in. |
| `frame-base.png`, `caption-*.png` | Generated overlays (header, lockup, lyric cards). |

## Source

`research/TYzS7dYQzxo/` — PatricKxxLee, "2017" (Official Music Video), 2:27,
published 2026-10-11. The edit uses 13 source shots and four vocal quotes; the
full 16:9 frame sits in a 1080×608 band on a blurred copy of itself so the
fisheye compositions are never cropped out.

## Status

- Guide cut: built and checked (45.0s, 1080×1920, audio stream 45.0s).
- VO: pending. Record from `vo-recording-guide.md`, then run
  `python build.py --vo <recording>`.
- Rights: the clip and the song audio are **not documented** in this folder.
  Confirm before publishing.

## Design

MainStay TV system: Archivo 400/700/900, one accent (signal blue `#2563eb`),
white/slate type, no invented claims. The blue rule sits on the same left axis
at the top lockup and on every lyric card.
