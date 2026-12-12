# Top 3 — Week 50 — publish & post kit

Package `2026-W50-top3` is **approved** (oatees (@mainstay), 2026-12-10). All
clearances confirmed. Public posting is done by the editor — the agent prepares
copy and assets, it does not log in or publish unattended.

**YouTube publish is currently blocked**: the MainStay TV channel is still at
Google's "Verify it's you" step in `studio.youtube.com`. Everything else in this
kit can go out without it, but the WhatsApp message wants the YouTube link, so
either wait for the channel or swap that line for a track list.

## Assets

| Asset | Path |
|---|---|
| Video (16:9, 1:26) | `Content-data/top3/2026-W50/top3-2026-W50.mp4` |
| Video vertical (9:16, 1:26, 1080×1920) | `Content-data/top3/2026-W50/top3-2026-W50-vertical.mp4` |
| Overdrive video (16:9, 1:26) | `Content-data/top3/2026-W50/top3-2026-W50-overdrive.mp4` |
| Overdrive vertical (9:16, 1:26, 1080×1920) | `Content-data/top3/2026-W50/top3-2026-W50-overdrive-vertical.mp4` |
| YouTube thumbnail (1280×720) | `brand/graphics/yt-top3-2026-W50.png` |
| Instagram graphic (1080×1350) | `brand/graphics/ig-top3-2026-W50.png` |
| TikTok graphic (1080×1920) | `brand/graphics/tiktok-top3-2026-W50.png` |
| WhatsApp graphic (1080×1080) | `brand/graphics/whatsapp-top3-2026-W50.png` |

The main cut is 16:9, letterboxed on TikTok/Reels/Shorts. Use the native
1080×1920 cut (`top3-2026-W50-vertical.mp4`, built with
`tools/make_top3_vertical.py`) on those surfaces instead: blurred full-frame
background, the excerpt centred, title above and handle below. Both cuts are
1:26; TikTok prefers under 60s, so trim #3 to ~12s and #2 to ~15s, keeping
Jollof at ~25s.

## Accounts

| Platform | Account |
|---|---|
| YouTube | MainStay TV (Brand Account) — blocked at verification |
| TikTok | https://www.tiktok.com/@mainstaytv267 |
| Instagram | https://www.instagram.com/mainstaytv/ |
| WhatsApp channel | https://whatsapp.com/channel/0029Vb6nwGOATRStcXTDpb2B |

Live handles are `@mainstaytv` (IG) and `@mainstaytv267` (TikTok); the brand kit's
`@mainstay` is the YouTube handle. Captions below use the live handles.

## YouTube (package destination)

1. Upload `top3-2026-W50.mp4` to the MainStay TV channel *(blocked until verification)*.
2. Title: `Top 3 SA Hip-Hop This Week: Jollof, 4Sho, GIMBA | MainStay`
3. Description: copy from `research/top3/2026-W50.md`.
4. Thumbnail: `yt-top3-2026-W50.png`.
5. Publish, then record the video URL against the package (status → `published`).

## TikTok — @mainstaytv267

**Caption**

```
Three SA hip-hop videos that ran this week. No algorithm, just the desk.

3. GIMBA - Hurricane Dan Fischer
2. 4Sho - Flow Jones Jr. ft. Yung Tyran
1. Jollof - G-TECH 2bit, Priddy Ugly, Giftinperson & Roiii

Which one you running back first?

#SAHipHop #MainStayTop3 #SouthAfricanMusic #HipHopTikTok
```

Steps: upload the vertical cut → paste caption → pick a cover frame → post. Links
in TikTok captions are not clickable, so the track list carries the context.

## Instagram — @mainstaytv (Reel)

**Caption**

```
Three videos. One week. Picked by the desk, not an algorithm.

3. GIMBA - Hurricane Dan Fischer
2. 4Sho - Flow Jones Jr. ft. Yung Tyran
1. Jollof - G-TECH 2bit, Priddy Ugly, Giftinperson & Roiii

One Soweto block as a film set. One house as a whole world. One yard as a
festival. Three ways to make a small budget look like a scene.

New Top 3 every week. Follow @mainstaytv.

#SAHipHop #MainStayTop3 #SouthAfricanMusic #HipHop #MusicDiscovery
```

Steps: Create → Reel → upload the vertical cut → paste caption → cover from
frame → share to feed.

## WhatsApp channel

**Message**

```
TOP 3 - WEEK 50

This week's three, picked by the desk:

3. GIMBA - Hurricane Dan Fischer
2. 4Sho - Flow Jones Jr. ft. Yung Tyran
1. Jollof - G-TECH 2bit, Priddy Ugly, Giftinperson & Roiii

Full countdown: [paste the YouTube link]

New Top 3 every week.
```

WhatsApp is broadcast-only: one post, video attached, no follow-up spam.

## Companion Shorts (optional, already scripted)

Three 45-60s artist-spotlight scripts are ready in `scripts/`:

| Script | Focus | Length |
|---|---|---|
| `scripts/jollof_short.md` | Who is G-TECH 2bit? | ~54s |
| `scripts/4sho_short.md` | Who is Flow Jones Jr.? | ~51s |
| `scripts/gimba_short.md` | Who is Hurricane Dan Fischer? | ~49s |

Post them as follow-ups after the Top 3, one per day, to stretch the week.

## Order

1. YouTube (if unblocked this week) — get the link.
2. TikTok and Instagram Reel — use the overdrive vertical cut for the countdown and the matching platform graphics as covers.
3. WhatsApp last — use the 1080×1080 graphic and carry the YouTube link.

## Rules that still apply

- No Spotify links or Spotify-derived data anywhere in the copy.
- Do not post the same asset twice on the same platform within 48 hours.
- If a platform blocks the upload, keep the post as `manual-required` and fix it
  by hand rather than marking it published.
