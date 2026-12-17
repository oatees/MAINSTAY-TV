# ARA AFRICA — 45-second Shorts

Local-only guide cuts for five ARA AFRICA songs. No Shorts are published or scheduled.

| Short | Source shape | Guide cut | Script checker | Status |
|---|---|---|---|---|
| Not Real | 2.35:1 | `not-real-45s/not-real-45s-guide.mp4` | 65 words | verified |
| Badimo Ba Mpitsa | 16:9 | `badimo-ba-mpitsa-45s/badimo-ba-mpitsa-45s-guide.mp4` | 66 words | verified |
| Ba Mpatla | 16:9 | `ba-mpatla-45s/ba-mpatla-45s-guide.mp4` | 61 words | verified |
| Mosetsana | 2.35:1 | `mosetsana-45s/mosetsana-45s-guide.mp4` | 65 words | verified |
| Kalahari Freestyle | 16:9 | `kalahari-freestyle-45s/kalahari-freestyle-45s-guide.mp4` | 55 words | verified |

## Shared format

- 1080×1920, 25fps, H.264/AAC, 45.000 seconds
- 16:9 or 2.35:1 source stays whole in a fixed footage band
- Header, lockup, blue rule, lyric cards, and shared end card
- End card: `ARA AFRICA / 5 SONGS. / 5 MOODS.` + `NEW MUSIC, WITH CONTEXT.`
- VO is silent in guide cuts and must be recorded by the creator in Canva

## Build each guide

```powershell
python build.py
```

## Add a creator recording

```powershell
python build.py --vo C:\path\to\voiceover.mp3
```

Rights: confirmed and approved by ARA AFRICA. Local-only; no publishing.
