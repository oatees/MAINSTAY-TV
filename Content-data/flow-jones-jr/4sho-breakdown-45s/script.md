# Flow Jones Jr. — "4Sho" feat. Yung Tyran · 45s VO breakdown

**Format:** 1080×1920, 45s, lyrics burned on the footage, VO recorded in Canva.
**Angle:** the guest verse steals it.
**Voice:** low and quick, no radio voice. Leave the gaps where the song quotes
play — do not read over them.

[0:02] Okay for sure. The hook. Two full rounds before the guest gets the mic.
[0:12] Flow's part is a list: bet on himself, bag like Nemo, ego. A good list.
[0:22] Then one thirty-two: the beat doesn't change. The rapper does. Yung Tyran.
[0:32] Money as ethos. Himself as C.E.O. Then his daughter, on Persian rugs.
[0:38] Okay for sure. Same beat, better verse. MainStay. New music, with context.

## On-screen lyrics (burned on the footage)

| master | card | text | highlight |
|---|---|---|---|
| 0:00.0–0:04.4 | Hook | OKAY FOR SURE | "SURE" white, rest slate |
| 0:08.9–0:13.6 | Guest verse 01 | GETTING MONEY IS REALLY THE ETHOS | "REALLY THE ETHOS" white |
| 0:18.6–0:23.3 | Guest verse 02 | I'M JUST MINDING MY BUSINESS LIKE CEO | "CEO" white |
| 0:28.3–0:33.2 | Guest verse 03 | MY DAUGHTER BE PLAYING ON PERSIAN RUGS | "PERSIAN RUGS" white |
| 0:38.4–0:45.0 | End | SAME BEAT. BETTER VERSE. / NEW MUSIC, WITH CONTEXT. | all white |

The blue rule (6px) sits left of every card. One accent only; emphasis comes
from scale and white-vs-slate, never a second colour.

## Edit map (master → source)

| master | source in–out | what it is |
|---|---|---|
| 0:00.0–0:02.2 | 0:00.0–0:02.2 | two women, teal kitchen |
| 0:02.2–0:03.75 | 0:02.2–0:03.75 | extreme close-up, hands, gemstone teeth |
| 0:03.75–0:09.4 | 0:50.0–0:55.65 | Flow close, chain, hands — VO 1 |
| 0:09.4–0:09.9 | 1:24.6–1:25.1 | grillz close-up, punch-in |
| 0:09.9–0:11.76 | 1:32.10–1:33.96 | line 1 quote, in sync on Yung Tyran |
| 0:11.76–0:18.6 | 1:33.96–1:40.8 | Tyran to the group — VO 2 |
| 0:18.6–0:19.6 | 1:35.2–1:36.2 | card 2 holds, Tyran close |
| 0:19.6–0:21.52 | 1:35.88–1:37.8 | line 2 quote, in sync |
| 0:21.52–0:28.6 | 1:37.8–1:44.88 | Tyran arms up, dancers — VO 3 |
| 0:28.6–0:29.3 | 1:54.6–1:55.3 | whip-pan blur into the last line |
| 0:29.3–0:31.82 | 1:55.78–1:58.30 | line 3 quote: Flow reacts, Tyran wide |
| 0:31.82–0:38.4 | 1:58.34–2:04.92 | Tyran full body to doorway — VO 4 |
| 0:38.4–0:45.0 | 2:16.8–2:23.4 | end card, room going dark |

## Audio map

- **Bed:** the intro loop, source 0:01.31–0:05.12, repeated. It is a 3.811 s
  two-bar loop (measured, autocorrelation 0.90 at 126 BPM), so it repeats
  cleanly under the whole cut at 0.18 gain, faded out 0:36.4–0:38.4.
- **Quotes (full level):**
  - "Okay for sure, for sure" 0:07.20–0:08.84 → master 0:00.80
  - "Getting money is really the ethos" 1:32.10–1:33.96 → master 0:09.90
  - "I'm just minding my business like CEO" 1:35.88–1:37.80 → master 0:19.60
  - "My daughter be playing on Persian rugs" 1:55.78–1:58.34 → master 0:29.30
- **VO:** recorded in Canva against `4sho-45s-guide.mp4`, normalized to
  −16 LUFS, dropped into the silent VO lane with `python build.py --vo <file>`.

## Proof notes (for the editor)

- [proof: transcript.json 7.20 — "Okay for sure, for sure." The next phrase
  starts at 8.90, so the quote ends in the gap at 8.84.]
- [proof: transcript.json 92.10 — "Getting money is really the ethos." ASR cue
  runs to 94.70 but the phrase gap is at 93.91–94.06.]
- [proof: transcript.json 94.70 + 96.70 — the ASR splits the line; "I'm just
  minding my" is 95.88–96.3 and "business like CEO" 96.32–97.72.]
- [proof: transcript.json 115.94 — "My daughter be playing on Persian rugs."
  Gap after "rugs" at 118.29–118.41.]
- [proof: the guest verse runs 1:32.10–2:00.49. Two full hooks come before it,
  at 0:07.20 and 1:14.90 — hence "two full rounds".]
- [proof: credit — the video title is "Flow Jones Jr. - 4Sho (feat. Yung
  Tyran)"; the YouTube artist line reads "FLOW JONES JR. and Yung Tyran". The
  performer on camera for the verse is the white tee and red cap, not Flow.]
- [proof: the source has one on-screen text element, the title card at
  0:04.9–0:06.0. It is not used; every word on screen is ours. The jacket shot
  at 0:03.8–0:04.5 carries a third-party clothing logo, so it is cut too.]
- [proof: no numbers, money figures or biography claims are made. "Persian
  rugs" is his own lyric; reading the detail as the verse's winning move is
  interpretation, and the VO says so in those terms.]
- [proof: "CEO" is written as the lyric says, not "C.E.O." — the VO says
  "C.E.O." and the card keeps the song's spelling.]

## Open items

- Rights for the clip and the song audio are not documented in this folder yet.
  Confirm before publishing (steering: confirmed rights + editor approval).
- The guide cut is built at `4sho-45s-guide.mp4`. VO recording and final mix are
  pending; record from `vo-recording-guide.md`, then run
  `python build.py --vo <file>` to write `4sho-45s.mp4`.
