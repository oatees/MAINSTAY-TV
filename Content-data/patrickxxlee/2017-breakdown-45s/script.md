# PatricKxxLee — "2017" · 45s VO breakdown

**Format:** 1080×1920, 45s, lyrics burned on the footage, VO recorded in Canva.
**Voice:** low and quick, no radio voice. Leave the gaps where the song quotes play — do not read over them.

[0:00] The title says 2017. The hook says it isn't.
[0:07] Three lines that hit different.
[0:12] He didn't buy the lifestyle. He built his own version of it, brick by brick.
[0:22] Not money. Not luck. Pain. A receipt, not a flex. You hear the difference?
[0:29] Last one.
[0:32] The come-up has a guest list. Some people don't make it.
[0:38] Three lines. One song. Title says 2017. Lines say otherwise. MainStay. New music, with context.

## On-screen lyrics (burned on the footage)

| master | card | text | highlight |
|---|---|---|---|
| 0:00.0–0:04.5 | Hook | THIS NOT 2017 | "2017" white, rest slate |
| 0:10.25–0:12.85 | Line 01 | BUILDING A HOUSE IN A TREE | "HOUSE IN A TREE" white |
| 0:19.85–0:22.45 | Line 02 | I PUT IN PAIN FOR MY PLACE | "PAIN" white |
| 0:29.85–0:32.45 | Line 03 | CUT YOU OFF THOUGHT WE WERE FAM | "FAM" white |
| 0:38.8–0:45.0 | End | THREE LINES. ONE SONG. / NEW MUSIC, WITH CONTEXT. | all white |

The blue rule (6px) sits left of every card. One accent only; emphasis comes
from scale and white-vs-slate, never a second colour.

## Edit map (master → source)

| master | source in–out | what it is |
|---|---|---|
| 0:00.0–0:04.6 | 0:00.0–0:04.6 | empty pool, white arrow, no performer |
| 0:04.6–0:06.84 | 0:07.4–0:09.64 | hook quote: "This not 217" |
| 0:06.84–0:10.4 | 0:12.4–0:15.96 | wide walk, vocal enters over the cut |
| 0:10.4–0:12.52 | 0:09.6–0:11.72 | line 1 quote, in sync |
| 0:12.52–0:17.0 | 0:16.04–0:20.52 | explain 1 |
| 0:17.0–0:20.0 | 0:20.52–0:23.52 | "Line two" build |
| 0:20.0–0:22.08 | 0:52.9–0:54.98 | line 2 quote, low fisheye, in sync |
| 0:22.08–0:28.4 | 0:54.98–1:01.3 | explain 2 |
| 0:28.4–0:30.0 | 1:01.3–1:02.9 | "Last one" |
| 0:30.0–0:31.92 | 1:12.6–1:14.52 | line 3 quote, crouched take, in sync |
| 0:31.92–0:36.8 | 1:14.52–1:19.4 | explain 3 |
| 0:36.8–0:38.8 | 1:47.0–1:49.0 | breath, empty pool |
| 0:38.8–0:45.0 | 1:50.0–1:56.2 | end card |

## Audio map

- **Bed:** instrumental intro 0:00.0–0:07.5 crossfaded (1.5s) into the
  instrumental outro 1:54.0–2:26.5, at 0.16 gain (−16 dB), faded out
  0:36.6–0:38.5. It ducks under every quote and VO line.
- **Quotes (full level):**
  - "This not 217" 0:07.52–0:09.64 → master 0:04.60
  - "Building a house in a tree" 0:09.68–0:11.80 → master 0:10.40
  - "I put in pain for my place" 0:52.96–0:55.04 → master 0:20.00
  - "Cut you off thought we were fam" 1:12.60–1:14.52 → master 0:30.00
- **VO:** recorded in Canva against `2017-45s-guide.mp4`, normalized to
  −16 LUFS, dropped into the silent VO lane with `python build.py --vo <file>`.

## Proof notes (for the editor)

- [proof: transcript.txt line 2, 7.52 — "This not 217."]
- [proof: transcript.txt line 3, 9.68 — "Building a house in a tree."]
- [proof: transcript.txt line 28, 52.96 — "I put in pain for my place."]
- [proof: transcript.txt line 38, 72.60 — "Cut you off thought we were fam."
  The earlier line at 1:10.2 is "Cut you off thought we were friends", so the
  quote starts at 1:12.60.]
- [proof: first vocal is 7.52; last vocal is 1:51.20 ("Cuz I went and did it
  again"). The bed uses 0:00–0:07.5 and 1:54.0–2:26.5, so no vocal is under the
  VO. The only later vocal is "Hey" at 2:26.85, outside the trim.]
- [proof: no on-screen text exists in the source video — every word on screen is ours.]
- The ASR transcript spells the opening line "This not 217". The song is titled
  "2017" and the on-screen text renders it as 2017; no other lyric is paraphrased.
- No claims about the artist's life, money or numbers are made.

## Open items

- Rights for the clip and the song audio are not documented in this folder yet.
  Confirm before publishing (steering: confirmed rights + editor approval).
- The guide cut is built at `2017-45s-guide.mp4` (45.0s, 1080×1920, audio 45.0s).
  VO recording and final mix are pending; record from `vo-recording-guide.md`,
  then run `python build.py --vo <file>` to write `2017-45s.mp4`.
