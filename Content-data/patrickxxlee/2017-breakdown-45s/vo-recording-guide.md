# VO recording guide — "2017" breakdown

**Record against:** `2017-45s-guide.mp4` (the cut with lyrics on screen and the song quotes already in place).
**Length:** exactly 45.0s. **Voice:** low, quick, conversational — around 150 wpm. No radio voice.

## Before you record

- Open Canva, create a 1080×1920 design, upload `2017-45s-guide.mp4`, and drop it on the page.
- Set the page/video to 45.0s. The guide is exactly 45.0s; do not trim it.
- Use headphones. If the guide plays out of speakers, the mic will record it and the mix will double.
- Record in one take if you can. A second take is fine — pick the better one.
- Leave the guide audio at normal level while you record so you can hear the quotes. You will mute it before export (below).

## Read sheet

Start each line at the time shown. The gaps are the song quotes — **do not talk over them**.

| Start | Read | Ends about |
|---|---|---|
| 0:00.0 | "The title says 2017. The hook says it isn't." | 0:03.6 |
| 0:06.9 | "Three lines that hit different." | 0:08.9 |
| 0:12.5 | "He didn't buy the lifestyle. He built his own version of it, brick by brick." | 0:18.5 |
| 0:22.1 | "Not money. Not luck. Pain. A receipt, not a flex. You hear the difference?" | 0:27.7 |
| 0:29.1 | "Last one." | 0:29.9 |
| 0:32.2 | "The come-up has a guest list. Some people don't make it." | 0:36.6 |
| 0:38.6 | "Three lines. One song. Title says 2017. Lines say otherwise. MainStay. New music, with context." | 0:44.6 |

## Do not talk here (song quotes)

| In | Out | Line |
|---|---|---|
| 0:04.6 | 0:06.84 | "This not 217" |
| 0:10.4 | 0:12.52 | "Building a house in a tree" |
| 0:20.0 | 0:22.08 | "I put in pain for my place" |
| 0:30.0 | 0:31.92 | "Cut you off thought we were fam" |

The instrumental bed runs underneath and fades out at 0:38.5. You do not need to fill every gap — the silence is part of the edit.

## Export and hand over

1. After recording, set the **guide video's volume to 0** in Canva. Leave the voiceover track at full level.
2. Export the design as **MP4** (1080×1920). The export should contain only your voice.
3. Send me that file. I extract the audio, normalise it, and drop it into the cut with `python build.py --vo <file>`.

If Canva will only export the mixed video, send that instead and tell me — I can mute the guide and keep your voice only if the mix allows it. A clean voice-only export is much better.

## What not to do

- Don't add music, reverb, or noise reduction in Canva. I do the mix here.
- Don't cut the pauses out. The gaps are timed to the song quotes.
- Don't read the lyrics; the lyrics are already burned on screen. You are explaining them.
