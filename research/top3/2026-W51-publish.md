# Top 3 — Week 51 — publish & post kit

Package `2026-W51-top3` is **draft** (not approved, not published). Track
recordings for the three picks are confirmed 2026-12-17 by oatees (@mainstay).
Title, description, thumbnail, social cards and three companion-short covers
are ready for review, in Blue on Ink. The four Top 3 cards and three short
covers use real frames from the source clips. The 1:26 source-excerpt video
cuts (16:9 and 9:16) with audio and three 56–57s companion shorts are rendered
for review. Source-video excerpt clearance and editor approval are pending. Do
not post yet.

## Assets

| Asset | Path | State |
|---|---|---|
| Video (16:9) | `Content-data/top3/2026-W51/top3-2026-W51.mp4` | Rendered for review: 1:26, source excerpts + audio, Blue on Ink. 30s silent text-only fallback remains available via `--text-only`. |
| Video vertical (9:16, 1080×1920) | `Content-data/top3/2026-W51/top3-2026-W51-vertical.mp4` | Rendered for review: 1:26, source excerpts + audio, Blue on Ink. 30s silent text-only fallback remains available via `--text-only`. |
| Companion short — Gino Luka (1080×1920) | `Content-data/shorts/crash-out-like-ye-9x16.mp4` | Rendered for review: 56.9s, burned-in captions, source audio, no spoken voice. Script: `scripts/crash_out_like_ye_short.md`. |
| Companion short — MACK. (1080×1920) | `Content-data/shorts/time-oclock-9x16.mp4` | Rendered for review: 56.9s, burned-in captions, source audio, no spoken voice. Script: `scripts/time_oclock_short.md`. |
| Companion short — ZIS & The Curator (1080×1920) | `Content-data/shorts/deep-in-my-heart-9x16.mp4` | Rendered for review: 57.0s, burned-in captions, source audio, no spoken voice. Script: `scripts/deep_in_my_heart_short.md`. Keep the explicit-content note in the description/caption only, off the card face. |
| YouTube thumbnail (1280×720) | `brand/graphics/yt-top3-2026-W51.png` | Ready for review: in-house Blue on Ink, real-frame triptych in editor order |
| Instagram graphic (1080×1350) | `brand/graphics/ig-top3-2026-W51.png` | Ready for review: in-house Blue on Ink, real-frame triptych in editor order |
| TikTok graphic (1080×1920) | `brand/graphics/tiktok-top3-2026-W51.png` | Ready for review: in-house Blue on Ink, real-frame triptych in editor order |
| WhatsApp graphic (1080×1080) | `brand/graphics/whatsapp-top3-2026-W51.png` | Ready for review: in-house Blue on Ink, real-frame triptych in editor order |
| Short cover — Gino Luka (1080×1920) | `brand/graphics/short-cover-crash-out-like-ye-2026-W51.png` | Ready for review: in-house Blue on Ink, real frame @ 0:36.5, footer `@mainstaytv · @mainstaytv267` |
| Short cover — MACK. (1080×1920) | `brand/graphics/short-cover-time-oclock-2026-W51.png` | Ready for review: in-house Blue on Ink, real frame @ 0:04.5, footer `@mainstaytv · @mainstaytv267` |
| Short cover — ZIS & The Curator (1080×1920) | `brand/graphics/short-cover-deep-in-my-heart-2026-W51.png` | Ready for review: in-house Blue on Ink, real frame @ 0:08.0, footer `@mainstaytv · @mainstaytv267`. Keep the explicit-content note in the caption only. |

All four cards and all three short covers use real frames extracted from the
three source clips recorded in `research/top3/2026-W51.md` (source-video rights
confirmed 2026-12-17): Gino Luka’s hallway (0:36.5), MACK.’s clean monochrome
crouch (0:04.5) and ZIS & The Curator against the high-rise (0:08.0). The
triptych reads left to right in editor order: `01` Gino Luka, `02` MACK., `03`
ZIS & The Curator. No generated or stock artist imagery is used, and the ZIS
explicit-content note never goes on a card face. Regenerate the cards with
`python tools/make_top3_social_graphics.py` and the covers with
`python tools/make_companion_short_covers.py` (source clips must sit at
`research/<id>/video.mp4`; frames cache in `.tools_cache/w51_graphics/`).

## Accounts

| Platform | Account |
|---|---|
| YouTube | MainStay TV (Brand Account), `@mainstaytv` — verify current channel state before upload |
| TikTok | https://www.tiktok.com/@mainstaytv267 |
| Instagram | https://www.instagram.com/mainstaytv/ |
| WhatsApp channel | https://whatsapp.com/channel/0029Vb6nwGOATRStcXTDpb2B |

Live handles are `@mainstaytv` (YouTube, Instagram, WhatsApp) and `@mainstaytv267`
(TikTok). Captions and cards use these handles.

## YouTube (package destination)

1. Confirm source-excerpt clearance end-to-end. Review the rendered 1:26 cuts with audio, the three companion shorts, the three short covers, the thumbnail, and the social cards.
2. Get explicit editor approval (status → `approved`).
3. Upload `top3-2026-W51.mp4` to the MainStay TV channel.
4. Title: `Top 3 SA Hip-Hop This Week: Gino Luka, MACK., ZIS | MainStay`
5. Description:

```
Three videos, three different visual rules. Picked by the MainStay desk—not ranked by an algorithm.

03. ZIS & The Curator — Deep In My Heart
02. MACK. — Time O’clock
01. Gino Luka — Crash Out Like Ye

One city setting with a sharp visual break. One monochrome performance with moving lyric fragments. One dark hallway that keeps returning between bright street scenes. Which visual idea stayed with you?

Content note: “Deep In My Heart” contains explicit language and violent lyrical references.

Full videos:
https://youtu.be/cxVWKLM7QjA
https://youtu.be/31NhhaS12DU
https://youtu.be/bSFHXYu2Rnk

New Top 3 every week. Subscribe for the next one.

#MainStayTop3 #MusicDiscovery #NewMusic

Music and rights remain with the artists and their rights holders. Featured for editorial coverage.
```

6. Thumbnail: `yt-top3-2026-W51.png` (Blue on Ink, real-frame triptych in editor order).
7. Publish, then record the video URL against the package (status → `published`).

## TikTok — @mainstaytv267

**Caption**

```
Three videos, three visual rules. No algorithm, just the desk.

3. ZIS & The Curator - Deep In My Heart
2. MACK. - Time O'clock
1. Gino Luka - Crash Out Like Ye

One city frame with a hard visual break. One monochrome setup with moving words and a skate detour. One dark hallway that keeps pulling back to the street.

Which visual rule would you borrow first?

Content note: "Deep In My Heart" has explicit lyrics.

#SAHipHop #MainStayTop3 #SouthAfricanMusic #HipHopTikTok
```

Steps: upload the vertical cut → paste caption → use
`tiktok-top3-2026-W51.png` as the cover → post. Links in TikTok captions are not
clickable, so the track list carries the context.

## Instagram — @mainstaytv (Reel)

**Caption**

```
Three videos. One week. Picked by the desk, not an algorithm.

3. ZIS & The Curator - Deep In My Heart
2. MACK. - Time O'clock
1. Gino Luka - Crash Out Like Ye

One city backdrop with a single high-contrast break. One monochrome performance with kinetic words and a skate detour. One dark hallway that keeps returning between bright street scenes.

Which visual idea stayed with you? Follow @mainstaytv.

Content note: "Deep In My Heart" contains explicit language and violent lyrical references.

#SAHipHop #MainStayTop3 #SouthAfricanMusic #MusicDiscovery
```

Steps: Create → Reel → upload the vertical cut → paste caption → use
`ig-top3-2026-W51.png` as the cover → share to feed.

## WhatsApp channel

**Message**

```
TOP 3 - WEEK 51

This week's three, picked by the desk:

3. ZIS & The Curator - Deep In My Heart
2. MACK. - Time O'clock
1. Gino Luka - Crash Out Like Ye

Full countdown: [paste the YouTube link]

New Top 3 every week.
```

WhatsApp is broadcast-only: one post, video attached, no follow-up spam. Use
`whatsapp-top3-2026-W51.png` as the preview image if the channel needs one.

## Companion shorts (TikTok / Instagram Reels / YouTube Shorts)

Three 1080×1920, 56–57s, caption-only shorts (no spoken voice) over each
video's own audio. Each uses the Blue on Ink palette; do not put the ZIS
explicit-content note on the card face — keep it in the caption. Use the
matching 1080×1920 real-frame cover from `brand/graphics/`:
`short-cover-crash-out-like-ye-2026-W51.png`,
`short-cover-time-oclock-2026-W51.png`, or
`short-cover-deep-in-my-heart-2026-W51.png`. Each uses one real frame from its
source clip and carries both handles in the footer.

Suggested captions (edit/approve before posting):

```
Gino Luka - "Crash Out Like Ye": one dark hallway keeps returning between the bright street scenes. A visual refrain, not a random cutaway. Full video on YouTube.
```

```
MACK. - "Time O'clock": one monochrome setup, kinetic yellow words, and a skate detour that resets the frame. Full video on YouTube.
```

```
ZIS & The Curator - "Deep In My Heart": one city frame against a high-rise, then a single high-contrast black-and-white break. Full video on YouTube.

Content note: "Deep In My Heart" contains explicit language and violent lyrical references.
```

Shorts are separate assets from the Top 3 countdown; avoid posting the same
asset twice on the same platform within 48 hours.

## Order

1. Confirm remaining clearances and review the rendered cuts, companion shorts, countdown cards, short covers, and copy.
2. Editor reviews and approves the package.
3. YouTube first — get the link.
4. TikTok and Instagram Reel with the vertical cut.
5. WhatsApp last, carrying the YouTube link.

## Rules that still apply

- No Spotify links or Spotify-derived data anywhere in the copy.
- Do not post the same asset twice on the same platform within 48 hours.
- If a platform blocks the upload, keep the post as `manual-required` and fix it
  by hand rather than marking it published.
- Do not state that the package is approved or published until the editor approves
  it and the platform confirms it.
