# Flow Jones Jr. — "4Sho" feat. Yung Tyran · 45s breakdown

A 45-second vertical song breakdown arguing one thing: the guest verse steals
it. Three quoted lines from Yung Tyran, burned-in lyric captions, a curatorial
VO, and the song's own two-bar intro loop as the bed. The VO is recorded by the
editor in Canva; the guide cut is built and waiting for that recording.

## Files

| File | What it is |
|---|---|
| `4sho-45s-guide.mp4` | 1080×1920, 25 fps, 45.0s. Lyrics burned in, four song quotes, bed, silent VO lane. Record the VO against this. |
| `script.md` | VO script with timings, on-screen lyrics, edit map, audio map, proof notes. |
| `vo-script.txt` | Clean read, no timings. |
| `vo-recording-guide.md` | Canva recording and handover steps. |
| `build.py` | Renderer. `python build.py` writes the guide; `python build.py --vo <file>` writes `4sho-45s.mp4` with the VO mixed in. |
| `frame-base.png`, `caption-*.png` | Generated overlays (header, lockup, lyric cards). |

## Source

`research/kOcDw_soA4w/` — Flow Jones Jr., "4Sho (feat. Yung Tyran)" (Official
Video), 2:48, published 2026-12-03. The edit uses 13 source shots and four
vocal quotes; the full 16:9 frame sits in a 1080×608 band on a blurred copy of
itself so the compositions are never cropped.

## The read

- Hook: "Okay for sure" is the door — two full rounds before the guest appears.
- The turn: 1:32. Same beat, different rapper, different temperature.
- The proof: ethos, C.E.O., and a daughter on Persian rugs.
- Button: same beat, better verse.

## Status

- Guide cut: built and checked — `4sho-45s-guide.mp4`, 25.9 MB, 45.0s,
  1080×1920, 25 fps, H.264/AAC, audio stream 45.0s.
- VO: pending. Record from `vo-recording-guide.md`, then run
  `python build.py --vo <recording>`.
- Rights: the clip and the song audio are **not documented** in this folder.
  Confirm before publishing.

## Design

MainStay TV system: Archivo 400/700/900, one accent (signal blue `#2563eb`),
white/slate type, no invented claims. The blue rule sits on the same left axis
at the top lockup and on every lyric card.
