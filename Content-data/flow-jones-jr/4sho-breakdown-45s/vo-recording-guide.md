# VO recording guide — "4Sho" breakdown

**Record against:** `4sho-45s-guide.mp4` (the cut with lyrics on screen and the song quotes already in place).
**Length:** exactly 45.0s. **Voice:** low, quick, conversational — around 150 wpm. No radio voice.

## Before you record

- Open Canva, create a 1080×1920 design, upload `4sho-45s-guide.mp4`, and drop it on the page.
- Set the page/video to 45.0s. The guide is exactly 45.0s; do not trim it.
- Use headphones. If the guide plays out of speakers, the mic will record it and the mix will double.
- Record in one take if you can. A second take is fine — pick the better one.
- Leave the guide audio at normal level while you record so you can hear the quotes. You will mute it before export (below).

## Read sheet

Start each line at the time shown. The gaps are the song quotes — **do not talk over them**.

| Start | Read | Ends about |
|---|---|---|
| 0:02.5 | "Okay for sure. The hook. Two full rounds before the guest gets the mic." | 0:08.1 |
| 0:12.3 | "Flow's part is a list: bet on himself, bag like Nemo, ego. A good list." | 0:17.9 |
| 0:22.1 | "Then one thirty-two: the beat doesn't change. The rapper does. Yung Tyran." | 0:26.9 |
| 0:32.2 | "Money as ethos. Himself as C.E.O. Then his daughter, on Persian rugs." | 0:37.4 |
| 0:38.6 | "Okay for sure. Same beat, better verse. MainStay. New music, with context." | 0:43.8 |

## Do not talk here (song quotes)

| In | Out | Line |
|---|---|---|
| 0:00.8 | 0:02.44 | "Okay for sure, for sure" |
| 0:09.9 | 0:11.76 | "Getting money is really the ethos" |
| 0:19.6 | 0:21.52 | "I'm just minding my business like CEO" |
| 0:29.3 | 0:31.88 | "My daughter be playing on Persian rugs" |

The intro loop runs underneath and fades out at 0:38.4, so the last card is
silent. You do not need to fill every gap — the silence is part of the edit.

## Time-sync notes

- **0:22 "Then one thirty-two"** — this is the song's own timestamp and it is
  true: the guest verse starts at 1:32 in the video. Say "one thirty-two", not
  "one twenty-two".
- **0:32 "C.E.O."** — say the letters, three beats: C, E, O. The card keeps the
  song's spelling, "CEO".
- **0:38 "Okay for sure"** — land it on the title card, then drop to the
  sign-off. Don't rush the last two sentences together.

## Export and hand over

1. After recording, set the **guide video's volume to 0** in Canva. Leave the voiceover track at full level.
2. Export the design as **MP4** (1080×1920). The export should contain only your voice.
3. Send me that file. I extract the audio, normalise it, and drop it into the cut with `python build.py --vo <file>`.

If Canva will only export the mixed video, send that instead and tell me — I can mute the guide and keep your voice only if the mix allows it. A clean voice-only export is much better.

## What not to do

- Don't add music, reverb, or noise reduction in Canva. I do the mix here.
- Don't cut the pauses out. The gaps are timed to the song quotes.
- Don't read the lyrics; the lyrics are already burned on screen. You are explaining them.
