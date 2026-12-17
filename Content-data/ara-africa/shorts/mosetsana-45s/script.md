# ARA AFRICA — "Mosetsana" · 45s VO breakdown

**Format:** 1080×1920, 45s, lyrics burned on the footage, VO recorded in Canva.
**Angle:** two colour worlds — golden hour and blue hour — around one Setswana line.
**Voice:** low and quick, no radio voice. Leave the gaps where the song quotes
play — do not read over them.
**Source:** ARA AFRICA, "Mosetsana" (An Amatra Film)
(`research/MpjVgZt7EvU/`), 2:52, 1920×816 (2.35:1).

[0:05] Golden hour, hard cut to blue. Same song, same line, two temperatures.
[0:13] The line stays in Setswana all the way. No subtitles, no glossary, no gloss.
[0:24] Same couplet, different light. A road, a guitar, a walker, and no translation.
[0:33] Then the title, sung once, and the dusk comes in to take it.
[0:38] Two colour worlds, one line, left in Setswana. MainStay. New music, with context.

## On-screen lyrics (burned on the footage)

| master | card | text | highlight |
|---|---|---|---|
| 0:00.0–0:04.4 | Opening line | MOTHO O TSERE / PELO YAME | both lines white |
| 0:08.9–0:13.6 | The next line | O E TSENTSE / MO KGWATLHENG | both lines white |
| 0:18.6–0:24.2 | The whole couplet | MOTHO O TSERE / PELO YAME / O E TSENTSE / MO KGWATLHENG | all four lines white |
| 0:28.3–0:33.2 | The title | KE MOSETSANA | white |
| 0:38.4–0:45.0 | End | ARA AFRICA / 5 SONGS. / 5 MOODS. / NEW MUSIC, WITH CONTEXT. | "5 SONGS." and "5 MOODS." white; "ARA AFRICA" slate |

The cards carry the song's own Setswana wording, set in caps, and nothing else:
no English, no translation, no gloss. The source's lowercase quotes, "..." and
"♫♪" notes are dropped; "mosetsaaana" is set as the source title spells it,
"MOSETSANA". The blue rule (6px) sits left of every card. One accent only.

## Edit map (master → source)

| master | source in–out | what it is |
|---|---|---|
| 0:00.0–0:00.8 | 0:33.21–0:34.01 | golden-hour close-up, clean; no source title |
| 0:00.8–0:02.96 | 0:20.34–0:22.50 | Q0 "motho o tsere pelo yame", in sync; hard cut to blue road |
| 0:02.96–0:05.20 | 0:45.38–0:47.62 | blue-hour tree, clean; VO 1 |
| 0:05.20–0:07.50 | 0:47.62–0:49.92 | blue-hour tree continues |
| 0:07.50–0:09.90 | 0:52.00–0:54.40 | blue-hour road walker with guitar |
| 0:09.90–0:11.70 | 0:22.76–0:24.56 | Q1 "o e tsentse mo kgwatlheng", in sync |
| 0:11.70–0:13.60 | 0:58.66–0:60.56 | blue-hour tree, close |
| 0:13.60–0:15.90 | 0:45.38–0:47.68 | blue-hour tree, close; VO 2 |
| 0:15.90–0:18.60 | 0:52.00–0:54.70 | blue-hour road walker |
| 0:18.60–0:19.60 | 0:59.58–0:60.58 | blue-hour tree hold under card 2 |
| 0:19.60–0:24.20 | 0:37.15–0:41.75 | Q2 whole couplet, warm guitar, in sync |
| 0:24.20–0:25.55 | 0:33.55–0:34.90 | golden-hour close-up, clean |
| 0:25.55–0:28.60 | 0:55.49–0:58.54 | green guitar close-up; VO 3 |
| 0:28.60–0:29.40 | 0:33.21–0:34.01 | golden-hour close-up under card 3 |
| 0:29.40–0:32.00 | 0:41.80–0:44.40 | Q3 "ke mosetsana", blue-hour walker, in sync |
| 0:32.00–0:38.40 | 1:02.52–1:08.92 | dusk field; VO 4 |
| 0:38.40–0:42.64 | 2:37.88–2:42.12 | end card, blue-hour tree, clean |
| 0:42.64–0:45.00 | 2:42.12–2:44.48 | end card, dusk silhouette, clean |

## Audio map

- **Bed:** the intro, source 0:00.0–0:19.6, played twice with a 0.8s equal-power
  crossfade (2 × 19.6 − 0.8 = 38.4s). Auto-levelled to −27 dB RMS (measured
  −27.5, ×1.05) and faded out 0:36.4–0:38.4. It ducks under the quotes and the
  VO. The intro is instrumental; the first vocal is at 0:20.34, outside the bed.
- **Quotes (full level, auto-levelled to −18.5 dB RMS, peak ceiling −1 dBFS,
  30ms fade-in / 100ms fade-out):**
  - "motho o tsere pelo yame" 0:20.34–0:22.50 (RMS −23.6, ×1.81) → master 0:00.80
  - "o e tsentse mo kgwatlheng" 0:22.76–0:24.56 (RMS −22.8, peak-limited ×1.43)
    → master 0:09.90
  - whole couplet 0:37.15–0:41.75 (RMS −14.4, ×0.62) → master 0:19.60
  - "ke mosetsana" 0:41.80–0:44.40 (RMS −13.0, ×0.53) → master 0:29.40
- **VO:** recorded in Canva against `mosetsana-45s-guide.mp4`, normalized to
  −16 LUFS, dropped into the silent VO lane with `python build.py --vo <file>`.

## Proof notes (for the editor)

- [proof: source duration 2:52 (172.8s), 1920×816 (2.35:1), 24fps. Scene-detect
  cuts: 0:15.58, 0:24.29, 0:28.58, 0:33.21, 0:37.08, 0:41.75, 0:45.38, 0:52.00,
  0:55.33, 0:58.54, 0:60.58, 0:65.92, 0:68.92, 0:72.38, ... 2:37.88, 2:42.12.]
- [proof: the source opens on golden-hour trees with its own yellow titles
  ("ARA AFRICA", "MOSETSANA", "AN AMATRA FILM") up to 0:15.5, then hard-cuts
  to blue road at 0:15.58 (`mo-open-cut.jpg`). The Short never uses the title
  section; it opens on the clean golden close-up at 0:33.21.]
- [proof: burned lyric text (`mo-burn-zoom.png`, `mo-title-zoom.png`):
  "motho o tsere pelo yame..." holds 0:20.5–0:22.25 and 0:37.5–0:39.25;
  "o e tsentse mo kgwatlheng" holds 0:22.5–0:24.0 and 0:39.5–0:41.65;
  "ke mosetsaaana" with two note symbols holds 0:42.0–0:44.25.]
- [proof: forced ASR on the Setswana vocal: pass 1 "motho o tsere pelo yame"
  0:20.34–0:22.50, "o e tsentse mo kgwatlheng" 0:22.76–0:24.56; pass 2
  "motho o tsere pelo yame" 0:37.20–0:39.32, "o e tsentse mo kgwatlheng"
  0:39.58–0:41.64, "ke mosetsana" 0:41.84–0:43.02. The title burn holds to
  0:44.25 and the vocal level stays up through 0:44.4, so the title quote uses
  0:41.80–0:44.40.]
- [proof: spelling. The card reads KE MOSETSANA, matching the source's own title
  card "MOSETSANA". The lyric burn stretches the word to "mosetsaaana" for the
  melisma; those extra a's and the two ♫♪ notes are dropped, the same way the
  other cards drop quotes, ellipses and mixed case. YAME and KGWATLHENG follow
  the burned line.]
- [proof: no translation. The cards are Setswana only; the VO never renders the
  lyric in English. "Same song, same line, two temperatures" and "Same couplet,
  different light" describe the edit's colour treatment, not the meaning of the
  line.]
- [proof: two colour worlds, verified frame by frame (`mo-15-37.jpg`,
  `mo-44-74.jpg`, `mo-118-133.jpg`, `mo-134-172.jpg`): golden close 0:33.21–
  0:35.2; blue road 0:18.50–0:24.42; blue walker/tree 0:44.5–0:55.3; warm
  guitar close 0:37.08–0:41.75; green guitar close 0:55.33–0:58.54; dusk field
  0:60.58–0:68.92; clean blue-hour tree 2:37.88–2:42.12 and dusk silhouette
  2:42.12–2:44.48 for the end card.]
- [proof: 2.35:1 source 1920×816 is scaled whole to 1080×460 at y=554 (no
  crop); the vertical frame is 1080×1920.]
- [proof: the source is a lyric video and keeps its own small white burned-in
  lines inside the footage band; our cards sit below the band and are the only
  text we burn in.]
- [proof: end card copy is shared by the five ARA AFRICA Shorts: "ARA AFRICA /
  5 SONGS. / 5 MOODS." with sub "NEW MUSIC, WITH CONTEXT." It does not appear
  at the open; the open is the song's own line only.]
- [proof: no views, chart positions, dates or biography claims. The VO contains
  no numbers.]
- [proof: no personal claims by the creator; the VO speaks as the channel.]

## Open items

- VO recording and final mix are pending. Record from `vo-recording-guide.md`,
  then run `python build.py --vo <file>` to write `mosetsana-45s.mp4`.
- Guide cut: `mosetsana-45s-guide.mp4` (built from this folder).
- Rights: confirmed and approved by ARA AFRICA
  (`spotlight/ARA-SPOTLIGHT-001/package.json`: `rights_confirmed: true`,
  `rights_confirmed_by: "ARA AFRICA"`, 2026-12-13). Local-only; no publishing.
- Shared end card: `ARA AFRICA / 5 SONGS. / 5 MOODS.` is reused by all five
  ARA AFRICA Shorts.
