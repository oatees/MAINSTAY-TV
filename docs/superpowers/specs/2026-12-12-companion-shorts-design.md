# Companion Shorts — design

Date: 2026-12-12

## Intent

The weekly Top 3 video has three companion artist-spotlight scripts in `scripts/`.
Turn each into a native 9:16 short for TikTok / Reels / YouTube Shorts so one
week's research produces three extra posts without new filming or research.

These are curation, not artist-owned edits: MainStay speaks as the channel,
gives context, and points to the full video.

## Goals

- Render three 1080x1920 H.264/AAC MP4s, one per script:
  - `jollof_short.md` → G-TECH 2bit — "Jollof"
  - `gimba_short.md` → Hurricane Dan Fischer — "GIMBA"
  - `4sho_short.md` → Flow Jones Jr. — "4Sho"
- Tell each story through large burned-in captions over the source video's own
  track. There is **no spoken voice anywhere** in these shorts.
- Follow the scripts' editor notes: beat-synced cuts, the specified frame holds,
  the SFX cues, and GIMBA's music dropout.
- Keep the music at a consistent, normalised level with short fades at both
  ends, except where an editor note calls for a dropout.
- Keep the caption wording from the scripts unchanged (grammar/spelling fixes
  only). The scripts are the approved source of facts and claims.

## Non-goals

- No publishing to any platform. Rendering only.
- No spoken narration, recorded voice, voice cloning or TTS package.
- No new scraping, research or changes to the three script files.
- No Spotify data, and no ranking calculated from engagement data.
- No re-cutting of the weekly Top 3 video.

## Anti-goals (what would make this a failure)

- Invented stats, credits or claims that are not in the script's editor notes.
- Spoken audio from any source other than the original music video.
- Captions too small or placed where TikTok/Reels UI covers them.
- Music so loud it fights the captions, or so quiet the short feels dead.
- Moving any asset out of `Content-data/`.

## Constraints

- Source footage: `research/tBSL3i7DSmI/video.mp4`, `research/Lmv6iRh-LUc/video.mp4`,
  `research/kOcDw_soA4w/video.mp4` (audio present in all three).
- Caption text and timecodes: the three files in `scripts/`. Lines between the
  `---` markers, each preceded by `[m:ss]`, are the caption cards, including the
  final "MainStay. New music, with context." line. Headings, editor notes and
  "What needs your OK" are not shown.
- Output: `Content-data/shorts/<slug>-9x16.mp4`. Nothing is written outside
  `Content-data/` except the build tool and its cache in `.tools_cache/`.
- Toolchain available: `imageio_ffmpeg` (ffmpeg binary), Pillow, numpy. No moviepy,
  no voice tools, no SFX library in the repo.
- Visual language follows `tools/make_top3_vertical.py`: navy `#0B1F3A`, blue
  `#2563EB`, white, Arial Black / Segoe UI from `C:\Windows\Fonts`; blurred
  full-frame background with the source frame centered.
- Each short lands in the 45–60s window stated in its script. The `[m:ss]`
  markers define when each caption card changes.

## Editor notes that must be honoured

- **Jollof** — cut on the beat; plate/glass clink on "table"; beat drop under
  the 0:25 numbers; hold the wide group frame at 0:42 through the question.
- **GIMBA** — hold the drone shot under "five hundred and sixty-three";
  distant taxi hoot on the 0:23 list; **no music from 0:32 to 0:38** (silence
  under that caption), then resume.
- **4Sho** — record scratch after "view count" at 0:00; beat change at "so
  either the algorithm's asleep" — speed the cuts there.

## Decisions made here

- **Timing comes from the script's timecodes**, with each card change snapped
  to the nearest detected beat (±0.15s) in that source track. Beat detection
  is done at build time from a decoded RMS envelope; no manual beat map.
- **Footage runs continuously** from the Top 3 start times (Jollof 18s, GIMBA
  14s, 4Sho 8s) to the end of each short. There is no 25s loop and no repeated
  action. The 4Sho "speed the cuts" beat is a faster caption-card cadence, not
  a change of source segment.
- **Frame holds** are produced by freezing the source frame for the duration
  of the named caption card, then resuming playback. The relevant frames are
  identified from the existing contact sheets and sampled frames.
- **SFX are synthesised procedurally with ffmpeg** (short noise/sine cues for
  clink, taxi hoot, record scratch and beat drop) because no SFX files exist in
  the repo. They are deliberate placeholders that can later be swapped for
  real recordings; the build must name them in its report.
- **Music level**: normalise the source track to about -14 LUFS with a true-peak
  limit, hold that level through the body except GIMBA's 0:32–0:38 dropout, and
  fade in/out at the ends. This is the "backmusic levelled perfectly"
  requirement. No ducking is needed because nothing is spoken.
- **Captions**: one idea per card, short lines only, large white Arial Black on
  a translucent navy panel, in the upper-middle safe area (above the TikTok/
  Reels caption bar). A small "MAINSTAY · @MAINSTAY" slug sits at the top.
  No captions are invented. The final script line is a regular caption card
  and holds to the end of the short.
- **Tool**: one new script `tools/make_companion_shorts.py`, modelled on
  `tools/make_top3_vertical.py`, with a `SHORTS` list holding slug, script path,
  source path, start time and its editor-note cues. Re-running it is
  deterministic and overwrites the three outputs.
- **Single source of truth for captions**: parse the `[m:ss]` blocks from the
  script files at build time rather than retyping the lines into the tool, so a
  future script edit flows through automatically.

## Left to the builder

- Implement the tool, run it, and verify each output with ffmpeg: resolution
  1080x1920, duration in the 45–60s window, audio stream present, GIMBA silent
  0:32–0:38, fades at both ends.
- Produce a small contact sheet of sampled output frames for visual QA and
  report where it is.
- Report exact commands run and results; no unverified claims.

## Open input required from the owner

None. All required assets are already in the repo.
