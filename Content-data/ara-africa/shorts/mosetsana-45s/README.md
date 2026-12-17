# ARA AFRICA — "Mosetsana" · 45s breakdown

A 45-second vertical song breakdown built around one line, left in Setswana,
and two colour worlds — golden hour and blue hour. Four quoted passes, burned-in
lyric cards, a curatorial VO, and a quiet intro bed built from the song's own
instrumental intro. The VO is recorded by the editor in Canva; the guide cut is
built and waiting for that recording.

## Files

| File | What it is |
|---|---|
| `mosetsana-45s-guide.mp4` | 1080×1920, 25 fps, 45.0s. Lyrics burned in, four song quotes, bed, silent VO lane. Record the VO against this. |
| `script.md` | VO script with timings, on-screen lyrics, edit map, audio map, proof notes. |
| `vo-script.txt` | Clean read, no timings. |
| `vo-recording-guide.md` | Canva recording and handover steps. |
| `build.py` | Renderer. `python build.py` writes the guide; `python build.py --vo <file>` writes `mosetsana-45s.mp4` with the VO mixed in. |
| `frame-base.png`, `caption-*.png` | Generated overlays (header, lockup, lyric cards). |

## Source

`research/MpjVgZt7EvU/` — ARA Africa, "Mosetsana" (An Amatra Film), 2:52,
1920×816 (2.35:1). The edit uses 18 source shots and four vocal quotes; the
full 2.35:1 frame sits in a 1080×460 band at y=554 on a blurred copy of itself,
so the frame is never cropped. The source's own yellow title sequence runs
0:00–0:15.5 and is not used. The source is a lyric video, so its small white
lines stay inside the band; our cards sit below it.

## The read

- Open: golden hour close-up, then a hard cut to the blue road for the first
  line.
- Turn: the same line on blue, then the couplet returns in the warm guitar
  close-up — same couplet, different light.
- Button: the title, "ke mosetsana", plays once over the blue-hour walker and
  the dusk field takes over.
- Rule: the lyric stays in Setswana. The cards are Setswana only; the VO never
  translates it.

## Design

MainStay TV system: Archivo 400/700/900, one accent (signal blue `#2563eb`),
white/slate type, no invented claims. Header: blue square + `MAINSTAY TV`, right
label `SONG BREAKDOWN`. Lockup: `ARA AFRICA  /  MOSETSANA`. The blue rule sits
on the same left axis at the lockup and on every lyric card. The shared end card
reads `ARA AFRICA / 5 SONGS. / 5 MOODS.` with sub `NEW MUSIC, WITH CONTEXT.`

## Status

- Guide cut: built from this folder — `mosetsana-45s-guide.mp4`.
- VO: pending. Record from `vo-recording-guide.md`, then run
  `python build.py --vo <recording>`.
- Rights: confirmed and approved by ARA AFRICA
  (`../spotlight/ARA-SPOTLIGHT-001/package.json`: `rights_confirmed: true`,
  `rights_confirmed_by: "ARA AFRICA"`). Local-only; no publishing step.
- Shared end card is reused across the five ARA AFRICA Shorts.
