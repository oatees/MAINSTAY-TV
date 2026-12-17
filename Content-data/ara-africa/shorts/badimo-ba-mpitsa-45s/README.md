# ARA AFRICA — "Badimo Ba Mpitsa" · 45s breakdown

A 45-second vertical song breakdown with one idea: a walk-in, a silhouette,
one mic, and a title that translates itself. Four quoted passes, burned-in
lyric cards, a curatorial VO, and a quiet intro bed built from the song's own
instrumental intro. The VO is recorded by the editor in Canva; the guide cut is
built and waiting for that recording.

## Files

| File | What it is |
|---|---|
| `badimo-ba-mpitsa-45s-guide.mp4` | 1080×1920, 25 fps, 45.0s. Lyrics burned in, four song quotes, bed, silent VO lane. Record the VO against this. |
| `script.md` | VO script with timings, on-screen lyrics, edit map, audio map, proof notes. |
| `vo-script.txt` | Clean read, no timings. |
| `vo-recording-guide.md` | Canva recording and handover steps. |
| `build.py` | Renderer. `python build.py` writes the guide; `python build.py --vo <file>` writes `badimo-ba-mpitsa-45s.mp4` with the VO mixed in. |
| `frame-base.png`, `caption-*.png` | Generated overlays (header, lockup, lyric cards). |

## Source

`research/8PCruxdKVbw/` — ARA Africa, "Badimo Ba Mpitsa (Lyric Visualizer)",
2:12, 1920×1080 (16:9). The edit uses 22 source shots and four vocal quotes;
the full 16:9 frame sits in a 1080×608 band at y=480 on a blurred copy of
itself, so the frame is never cropped. The source is a lyric visualizer, so its
own title boxes stay inside the band; our cards sit below it.

## The read

- Open: walk toward camera, then the title line lands with its translation.
- Turn: the first line is plain — "things take time, I know".
- Build: the prayer line types itself out while he sings it.
- Button: the title comes back over the landscape; no new scene, no new face.

## Design

MainStay TV system: Archivo 400/700/900, one accent (signal blue `#2563eb`),
white/slate type, no invented claims. Header: blue square + `MAINSTAY TV`, right
label `SONG BREAKDOWN`. Lockup: `ARA AFRICA  /  BADIMO BA MPITSA`. The blue
rule sits on the same left axis at the lockup and on every lyric card. The
shared end card reads `ARA AFRICA / 5 SONGS. / 5 MOODS.` with sub
`NEW MUSIC, WITH CONTEXT.`

## Status

- Guide cut: built from this folder — `badimo-ba-mpitsa-45s-guide.mp4`.
- VO: pending. Record from `vo-recording-guide.md`, then run
  `python build.py --vo <recording>`.
- Rights: confirmed and approved by ARA AFRICA
  (`../spotlight/ARA-SPOTLIGHT-001/package.json`: `rights_confirmed: true`,
  `rights_confirmed_by: "ARA AFRICA"`). Local-only; no publishing step.
- Shared end card is reused across the five ARA AFRICA Shorts.
