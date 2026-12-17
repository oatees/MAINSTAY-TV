# VO recording guide — "Not Real" breakdown

**Record against:** `not-real-45s-guide.mp4` (the cut with lyrics on screen and
the song quotes already in place).
**Length:** exactly 45.0s. **Voice:** low, quick, conversational — around 145 wpm.
No radio voice.

## Before you record

- Open Canva, create a 1080×1920 design, upload `not-real-45s-guide.mp4`, and
  drop it on the page.
- Set the page/video to 45.0s. The guide is exactly 45.0s; do not trim it.
- Use headphones. If the guide plays out of speakers, the mic will record it
  and the mix will double.
- Record in one take if you can. A second take is fine — pick the better one.
- Leave the guide audio at normal level while you record so you can hear the
  quotes. You will mute it before export (below).

## Read sheet

Start each line at the time shown. The gaps are the song quotes — **do not talk
over them**. There are four quote gaps; the first is long (the opening line
runs over the field → interior cut).

| Start | Read | Ends about |
|---|---|---|
| 0:05.2 | "No face for forty-three seconds. Just the field and power lines." | 0:09.8 |
| 0:13.4 | "Then the same line flips: love is not, or is it real? Eight seconds apart." | 0:19.6 |
| 0:23.4 | "No answer, either way. The video just keeps asking, and the field never moves." | 0:29.2 |
| 0:32.7 | "Interior, then right back to the field. The question ends right where it started." | 0:38.1 |
| 0:38.6 | "Still no answer. Still no answer. MainStay. New music, with context." | 0:43.2 |

## Do not talk here (song quotes)

| In | Out | Line |
|---|---|---|
| 0:00.80 | 0:04.94 | "cause love is real or is it not?" |
| 0:09.95 | 0:13.25 | "cause love is not or is it real?" |
| 0:19.70 | 0:23.14 | "cause love is real or is it not?" |
| 0:29.40 | 0:32.50 | "cause love is not or is it real?" |

The intro bed runs underneath and fades out at 0:38.4, so the last card is
silent. You do not need to fill every gap — the breath after each quote is
part of the edit.

## Time-sync notes

- **0:05 "forty-three seconds"** — that is the measured time before the first
  cut from the field to the interior (0:43.08). Say "forty-three", not "forty".
- **0:13 "Eight seconds apart"** — the original line starts at 0:42.30 in the
  source and the flip starts at 0:50.56: 8.26 seconds. Say "eight seconds".
- **0:13 "love is not, or is it real?"** — this is the song's flip, read as a
  question, not a statement. Small lift on "real".
- **0:32 "Interior, then right back to the field"** — the source cuts inside at
  0:43.08 and returns to the field at 1:08.96. Keep "Interior" clipped; do not
  add "the" before it.
- **0:38 "Still no answer. Still no answer."** — land both on the shared end
  card, then drop to the sign-off. Don't rush the two sentences together.

## Export and hand over

1. After recording, set the **guide video's volume to 0** in Canva. Leave the
   voiceover track at full level.
2. Export the design as **MP4** (1080×1920). The export should contain only your
   voice.
3. Send me that file. I extract the audio, normalise it, and drop it into the
   cut with `python build.py --vo <file>`.

If Canva will only export the mixed video, send that instead and tell me — I
can mute the guide and keep your voice only if the mix allows it. A clean
voice-only export is much better.

## What not to do

- Don't add music, reverb, or noise reduction in Canva. I do the mix here.
- Don't cut the pauses out. The gaps are timed to the song quotes.
- Don't read the lyrics; the lyrics are already burned on screen. You are
  explaining them.
