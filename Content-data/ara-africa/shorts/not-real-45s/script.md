# ARA AFRICA — "Not Real" · 45s VO breakdown

**Format:** 1080×1920, 45s, lyrics burned on the footage, VO recorded in Canva.
**Angle:** the same question backwards, eight seconds apart.
**Voice:** low and quick, no radio voice. Leave the gaps where the song quotes
play — do not read over them.
**Source:** ARA AFRICA, "Not Real (Official Lyric Music Video)"
(`research/7H8D69ur6zg/`), 2:13, 1920×816 (2.35:1).

[0:05] No face for forty-three seconds. Just the field and power lines.
[0:13] Then the same line flips: love is not, or is it real? Eight seconds apart.
[0:23] No answer, either way. The video just keeps asking, and the field never moves.
[0:32] Interior, then right back to the field. The question ends right where it started.
[0:38] Still no answer. Still no answer. MainStay. New music, with context.

## On-screen lyrics (burned on the footage)

| master | card | text | highlight |
|---|---|---|---|
| 0:00.0–0:04.4 | Opening line | CAUSE LOVE / IS REAL / OR IS IT NOT? | "IS REAL" and "OR IS IT NOT?" white, rest slate |
| 0:08.9–0:13.6 | Eight seconds later | CAUSE LOVE / IS NOT / OR IS IT REAL? | "IS NOT" and "OR IS IT REAL?" white, rest slate |
| 0:18.6–0:23.4 | It comes back around | CAUSE LOVE / IS REAL / OR IS IT NOT? | "IS REAL" and "OR IS IT NOT?" white, rest slate |
| 0:28.3–0:33.2 | Flipped again | CAUSE LOVE / IS NOT / OR IS IT REAL? | "IS NOT" and "OR IS IT REAL?" white, rest slate |
| 0:38.4–0:45.0 | End | ARA AFRICA / 5 SONGS. / 5 MOODS. / NEW MUSIC, WITH CONTEXT. | "5 SONGS." and "5 MOODS." white; "ARA AFRICA" slate |

The cards carry the song's own wording, set in caps. The source's lowercase
quotes, "..." punctuation and ellipses are dropped; the question mark stays.
The blue rule (6px) sits left of every card. One accent only; emphasis comes
from scale and white-vs-slate, never a second colour.

## Edit map (master → source)

| master | source in–out | what it is |
|---|---|---|
| 0:00.0–0:00.8 | 0:00.0–0:00.8 | empty field, no face; tiny source "ARA AFRICA" tag arrives at 0:00.7 |
| 0:00.8–0:04.94 | 0:42.30–0:46.44 | Q1 original line, in sync; hard cut field → interior at 0:43.08 |
| 0:04.94–0:09.40 | 0:46.44–0:50.90 | interior at the mic, spiral masks and clocks; VO 1 |
| 0:09.40–0:09.95 | 1:08.20–1:08.75 | punch-in, clean interior close-up |
| 0:09.95–0:13.25 | 0:54.00–0:57.30 | Q2 flipped line, in sync |
| 0:13.25–0:18.60 | 1:12.00–1:17.35 | back to the field, distant walker and pylons; VO 2 |
| 0:18.60–0:19.70 | 1:24.95–1:26.05 | card 2 holds; clean field shot |
| 0:19.70–0:23.14 | 1:20.06–1:23.50 | Q3 original line returns, in sync |
| 0:23.14–0:28.60 | 1:34.00–1:39.46 | field crosses to the small shed; VO 3 |
| 0:28.60–0:29.40 | 1:39.46–1:40.26 | card 3 holds; field |
| 0:29.40–0:32.50 | 1:27.54–1:30.64 | Q4 flipped line returns, in sync |
| 0:32.50–0:38.40 | 1:46.00–1:51.90 | field, walker, pylons; VO 4 |
| 0:38.40–0:45.00 | 2:04.80–2:11.40 | end card over the closing field |

## Audio map

- **Bed:** the intro, source 0:00.0–0:19.6, played twice with a 0.8s
  equal-power crossfade (2 × 19.6 − 0.8 = 38.4s). Auto-levelled to −27 dB RMS
  and faded out 0:36.4–0:38.4. It ducks under the quotes and the VO. The range
  is instrumental; the first source lyric burn-in is around 0:20.
- **Quotes (full level, auto-levelled to −18.5 dB RMS, peak ceiling −1 dBFS,
  30ms fade-in / 100ms fade-out):**
  - "cause love is real or is it not?" 0:42.30–0:46.44 → master 0:00.80
  - "cause love is not or is it real?" 0:54.00–0:57.30 → master 0:09.95
  - "cause love is real or is it not?" 1:20.06–1:23.50 → master 0:19.70
  - "cause love is not or is it real?" 1:27.54–1:30.64 → master 0:29.40
- **VO:** recorded in Canva against `not-real-45s-guide.mp4`, normalized to
  −16 LUFS, dropped into the silent VO lane with `python build.py --vo <file>`.

## Proof notes (for the editor)

- [proof: first hard cut is at 0:43.08 (scene-detect cut list: 0:31.00,
  0:43.08, 0:57.38, 1:08.96, 1:38.83). Contact sheet 0:00–0:40 and frames
  0:42.3–0:43.0 show only field, pylons and a distant walker; the performer's
  face first appears in the interior at 0:43.1+.]
- [proof: burned source text (0.5s strips `nr-text-47-58.jpg`):
  "cause love is real or is it not?" holds 0:47.0–0:51.0; "cause love is not or
  is it real?" holds 0:51.5–0:57.0. Audio word timings (local ASR on
  0:40–1:00): original 0:42.30–0:46.44; flip passes 0:50.56–0:53.74 and
  0:54.00–0:57.30. 0:50.56 − 0:42.30 = 8.26s.]
- [proof: later burned source text (strips `nr-text-79-95.jpg`): original
  returns 1:20.5–1:24.5; flip returns 1:27.5–1:33.5. Audio 1:20.06–1:23.50 and
  1:27.54–1:30.64. The source also repeats the original order at
  1:23.6–1:26.4 and 1:34.0–1:36.5, not used.]
- [proof: "no answer" is an editorial reading, not a lyric claim: every quoted
  pass is the same question with "real" and "not" swapped. There is no answer
  line in these passes.]
- [proof: no face before the cut — source 0:00–0:43.08 is field, pylons, a
  small distant walker; "forty-three seconds" is the first cut at 0:43.08.]
- [proof: 2.35:1 source 1920×816 is scaled whole to 1080×460 at y=554 (no
  crop); the vertical frame is 1080×1920.]
- [proof: the source is a lyric video and keeps its own small yellow burned-in
  lines inside the footage band; our cards sit below the band and are the only
  text we burn in. Sampled clean source frames used under cards/VO 4:
  1:08.2–1:08.75, 1:24.95–1:26.05, 1:46.0–1:51.9.]
- [proof: end card copy is shared by the five ARA AFRICA Shorts: "ARA AFRICA /
  5 SONGS. / 5 MOODS." with sub "NEW MUSIC, WITH CONTEXT." It does not appear
  at the open; the open is the song's question only.]
- [proof: no views, chart positions, dates or biography claims. The only
  numbers in the VO are timings measured from the source: 43 seconds (first
  cut 43.08), 8 seconds (audio start 42.30 → 50.56 = 8.26s).]
- [proof: no personal claims by the creator; the VO speaks as the channel.]

## Open items

- VO recording and final mix are pending. Record from `vo-recording-guide.md`,
  then run `python build.py --vo <file>` to write `not-real-45s.mp4`.
- Guide cut: `not-real-45s-guide.mp4` (built from this folder).
- Rights: confirmed and approved by ARA AFRICA
  (`spotlight/ARA-SPOTLIGHT-001/package.json`: `rights_confirmed: true`,
  `rights_confirmed_by: "ARA AFRICA"`, 2026-12-13). Local-only; no publishing.
- Shared end card: `ARA AFRICA / 5 SONGS. / 5 MOODS.` is reused by all five
  ARA AFRICA Shorts.
