# ARA AFRICA — "Badimo Ba Mpitsa" · 45s VO breakdown

**Format:** 1080×1920, 45s, lyrics burned on the footage, VO recorded in Canva.
**Angle:** a walk-in, a silhouette, one mic — and a title that translates itself.
**Voice:** low and quick, no radio voice. Leave the gaps where the song quotes
play — do not read over them.
**Source:** ARA AFRICA, "Badimo Ba Mpitsa (Lyric Visualizer)"
(`research/8PCruxdKVbw/`), 2:12, 1920×1080 (16:9).

[0:05] Walk-in, silhouette, one mic. Badimo ba mpitsa: the ancestors are calling me.
[0:13] Then the first line lands plain, no metaphor: things take time, I know.
[0:23] The next one types itself out: I pray Modimo guide me and help me grow.
[0:33] Same room, same mic. The title comes back, and nothing new ever arrives.
[0:38] No new scene. No new face at all. MainStay. New music, with context.

## On-screen lyrics (burned on the footage)

| master | card | text | highlight |
|---|---|---|---|
| 0:00.0–0:04.4 | Opening line | BADIMO / BA MPITSA + THE ANCESTORS ARE CALLING ME | both title lines white; translation slate |
| 0:08.9–0:13.6 | The first line | THINGS TAKE / TIME I KNOW | both lines white |
| 0:18.6–0:23.4 | Typed out while he sings it | I PRAY MODIMO / GUIDE ME AND / HELP ME GROW | all white |
| 0:28.3–0:33.2 | The title comes back | BADIMO / BA MPITSA | both white |
| 0:38.4–0:45.0 | End | ARA AFRICA / 5 SONGS. / 5 MOODS. / NEW MUSIC, WITH CONTEXT. | "5 SONGS." and "5 MOODS." white; "ARA AFRICA" slate |

The cards carry the song's own wording, set in caps. The source's lyric boxes
use mixed case and a hand-drawn face; our cards drop that styling and keep only
the words. The translation under the opening line is the confirmed reading of
"Badimo ba mpitsa" — the ancestors are calling me. The blue rule (6px) sits left
of every card. One accent only.

## Edit map (master → source)

| master | source in–out | what it is |
|---|---|---|
| 0:00.0–0:00.8 | 0:02.0–0:02.8 | walk toward camera, small source "Ara Africa" tag |
| 0:00.8–0:04.14 | 1:46.66–1:50.00 | Q0 title line, in sync; title box lands 1:48.0 |
| 0:04.14–0:05.20 | 1:50.00–1:51.06 | close at the mic continues |
| 0:05.20–0:07.50 | 0:04.95–0:07.25 | walk away, back to camera; VO 1 |
| 0:07.50–0:07.95 | 0:08.00–0:08.45 | silhouette |
| 0:07.95–0:08.45 | 0:11.45–0:11.95 | silhouette, second angle |
| 0:08.45–0:09.40 | 0:12.20–0:13.15 | close at the mic |
| 0:09.40–0:09.95 | 0:35.60–0:36.15 | clean punch-in |
| 0:09.95–0:12.40 | 1:10.85–1:13.30 | Q1 "things take time i know", in sync |
| 0:12.40–0:13.60 | 1:18.50–1:19.70 | clean close; VO 2 |
| 0:13.60–0:15.90 | 1:45.00–1:47.30 | torso and mic insert |
| 0:15.90–0:18.60 | 1:50.50–1:53.20 | clean close |
| 0:18.60–0:19.60 | 1:59.00–2:00.00 | landscape hold under card 2 |
| 0:19.60–0:23.05 | 1:13.30–1:16.75 | Q2 prayer line, in sync |
| 0:23.05–0:25.55 | 0:12.30–0:14.80 | close at the mic; VO 3 |
| 0:25.55–0:28.60 | 1:40.45–1:43.50 | "coz badimo ba mpitsa" box |
| 0:28.60–0:29.40 | 1:44.00–1:44.80 | clean close under card 3 |
| 0:29.40–0:32.84 | 1:53.12–1:56.56 | Q3 title line, in sync |
| 0:32.84–0:38.40 | 1:56.56–2:02.12 | head, landscape, hook box; VO 4 |
| 0:38.40–0:41.75 | 1:40.00–1:43.35 | end card over the hook box |
| 0:41.75–0:44.45 | 1:57.55–2:00.25 | end card over the landscape |
| 0:44.45–0:45.00 | 1:50.50–1:51.05 | end card, clean close |

## Audio map

- **Bed:** the intro, source 0:00.0–0:10.2, played four times with 0.8s
  equal-power crossfades (4 × 10.2 − 3 × 0.8 = 38.4s). Auto-levelled to −27 dB
  RMS (measured −21.5, ×0.53) and faded out 0:36.4–0:38.4. It ducks under the
  quotes and the VO. The intro is music and room tone; the first lyric box lands
  at 0:15.0, outside the bed.
- **Quotes (full level, auto-levelled to −18.5 dB RMS, peak ceiling −1 dBFS,
  30ms fade-in / 100ms fade-out):**
  - "badimo ba mpitsa" 1:46.66–1:50.00 (RMS −20.6, ×1.27) → master 0:00.80
  - "things take time i know" 1:10.85–1:13.30 (RMS −21.2, ×1.37) → master 0:09.95
  - "i pray modimo guide me and help me grow" 1:13.30–1:16.75 (RMS −22.3, ×1.54)
    → master 0:19.60
  - "badimo ba mpitsa" 1:53.12–1:56.56 (RMS −21.6, ×1.43) → master 0:29.40
- **VO:** recorded in Canva against `badimo-ba-mpitsa-45s-guide.mp4`, normalized
  to −16 LUFS, dropped into the silent VO lane with `python build.py --vo <file>`.

## Proof notes (for the editor)

- [proof: source duration 2:12 (131.9s), 1920×1080, 30fps. Scene-detect cuts:
  0:01.23, 0:01.37, 0:02.77, 0:31.90, 0:55.83, 0:57.20, 1:12.17, 1:36.10,
  1:38.50, 1:58.33, 2:01.17.]
- [proof: walk-in 0:02.0–0:04.0 (toward camera, small "Ara Africa" script);
  walk-away 0:05.0–0:07.4; silhouettes 0:08.0–0:08.45 and 0:11.45–0:11.95;
  close at the mic 0:12.2–0:14.7 (title box 0:12.5–0:13.7, clean again 0:14.0).
  Contact sheets `bd-open-sheet.jpg`, `bd-close-frames.jpg`.]
- [proof: the title box "BADIMO BA MPITSA" burns at 1:48.0–1:50.0 and again at
  1:54.0–1:56.56; a "COZ BADIMO BA MPITSA" box holds 1:40.5–1:43.5. The audio
  passes measured at 1:46.66–1:50.00 and 1:53.12–1:56.56.]
- [proof: "things take time i know" burns 1:11.6–1:13.1; local ASR hears the
  pass at 1:10.88–1:13.22. The quote uses 1:10.85–1:13.30.]
- [proof: "i pray modimo guide me and help me grow" types in 1:13.75–1:14.5 and
  holds full 1:14.5–1:16.5; local ASR hears it 1:13.22–1:16.56. The quote uses
  1:13.30–1:16.75.]
- [proof: one mic, one location. The same condenser mic is in frame in every
  setup (walk-away, silhouette, close, torso insert); there is no second mic and
  no second performer in the source.]
- [proof: 16:9 source 1920×1080 is scaled whole to 1080×608 at y=480 (no crop);
  the vertical frame is 1080×1920.]
- [proof: the source is a lyric visualizer and keeps its own black-and-white
  title boxes inside the footage band; our cards sit below the band and are the
  only text we burn in. The end-card section deliberately uses the
  "COZ BADIMO BA MPITSA" box and the clean landscape.]
- [proof: end card copy is shared by the five ARA AFRICA Shorts: "ARA AFRICA /
  5 SONGS. / 5 MOODS." with sub "NEW MUSIC, WITH CONTEXT." It does not appear
  at the open; the open is the song's title and translation only.]
- [proof: no views, chart positions, dates or biography claims. The VO contains
  no numbers.]
- [proof: no personal claims by the creator; the VO speaks as the channel.]

## Open items

- VO recording and final mix are pending. Record from `vo-recording-guide.md`,
  then run `python build.py --vo <file>` to write `badimo-ba-mpitsa-45s.mp4`.
- Guide cut: `badimo-ba-mpitsa-45s-guide.mp4` (built from this folder).
- Rights: confirmed and approved by ARA AFRICA
  (`spotlight/ARA-SPOTLIGHT-001/package.json`: `rights_confirmed: true`,
  `rights_confirmed_by: "ARA AFRICA"`, 2026-12-13). Local-only; no publishing.
- Shared end card: `ARA AFRICA / 5 SONGS. / 5 MOODS.` is reused by all five
  ARA AFRICA Shorts.
