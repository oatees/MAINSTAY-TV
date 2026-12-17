# Weekly Top 3 — candidate pool

Holding list for the YouTube-only weekly Top 3 (`specs/001-youtube-top-three/`).
Candidates are **not** a package. A package needs exactly three distinct, ordered
tracks plus confirmed publication rights and explicit editor approval before it can
be created in `agent/mainstay.db` (`weekly_top3_*` tables).

Selection is editorial only — no streaming or Spotify data is used, now or later.

## Candidates

| # | Added | Track | Artist | Channel | Views at capture | Length | Published | Editorial source (why) | Rights | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-01 | Ex Ya Moeketsi (Engineered by Blxckwreckz) | JNS MusiQ ft. Dukiigonegreen & Tauryyung8643 | Joint Effort | 64,163 | 2:47 | 2026-10-29 | Highest-viewed video in the SA hip-hop study batch; title-as-gossip hook ("who is Moeketsi's ex?") and raw kasi street performance (white cars, handheld mic, "LACOSTE" chain). Fastest edit measured: ~8.3 cuts/10s. | confirmed 2026-12-01 | research/I8GjC-phc5U/notes.md |
| 2 | 2026-12-01 | PVT | GIFTINPERSON | Giftinperson | 29,613 | 1:53 | 2026-08-15 | Repeated spoken anchors ("Oh, my bad", "I know what I want in my life") plus a recurring white redaction bar that makes the title a question. Social-paced edit: ~4.9 cuts/10s. | confirmed 2026-12-01 | research/t3r9UH5wy5o/notes.md |
| 3 | 2026-12-01 | 2017 (Official Music Video) | PatricKxxLee | PatricKxxLee | 38,517 | 2:27 | 2026-10-11 | Shortlisted as the third. Title-as-question with a denial hook ("This not 217") and a single-location fisheye empty-pool visual identity; calm ~2.5 cuts/10s gives the package a slow, cinematic counterweight to the other two. Reused from batch 1. | confirmed 2026-12-01 | research/TYzS7dYQzxo/notes.md |

## 2026-W51 — editor-supplied order, recording rights confirmed

| position | Added | Track | Artist | Channel | Views at capture | Length | Published | Editorial source (why) | Rights | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-17 | Crash Out Like Ye (Official Music Video) | Gino Luka | Luka | — (no API key) | 2:17 | 2026-12-11 | Editor-supplied pick for this week's Top 3; street performance / hallway visual contrast. | confirmed 2026-12-17 | research/bSFHXYu2Rnk/notes.md |
| 2 | 2026-12-17 | Time O’clock (VISUALIZER) | MACK. | MACK. | — (no API key) | 1:45 | 2026-12-14 | Editor-supplied pick for this week's Top 3; monochrome performance and kinetic lyric type. | confirmed 2026-12-17 | research/31NhhaS12DU/notes.md |
| 3 | 2026-12-17 | Deep In My Heart (Official Music Video) | ZIS & The Curator | ZIS | — (no API key) | 1:39 | 2026-12-15 | Editor-supplied pick for this week's Top 3; urban performance with explicit lyrics. | confirmed 2026-12-17 | research/cxVWKLM7QjA/notes.md |

Videos: [Ex Ya Moeketsi](https://youtu.be/I8GjC-phc5U) ·
[2017](https://youtu.be/TYzS7dYQzxo) ·
[PVT](https://youtu.be/t3r9UH5wy5o). All three also appear in
`research/batches/2026-12-01_sa-hip-hop-2/ideas.csv`.

## Status

### 2026-W49
- All three are selected into package `2026-W49-top3` — see
  `research/top3/2026-W49.md`.
- Recording and footage rights confirmed; package approved by oatees (@mainstay)
  on 2026-12-02.
- YouTube title, description, thumbnail and a 1:26 video are done. Publishing is
  manual — copy and steps in `research/top3/2026-W49-publish.md`.

### 2026-W51
- All three are selected into package `2026-W51-top3` (draft) — see
  `research/top3/2026-W51.md`.
- Track recordings confirmed 2026-12-17 by oatees (@mainstay). Title, description,
  Blue on Ink thumbnail and social cards are ready for review. Publish copy is in
  `research/top3/2026-W51-publish.md`.
- Draft text-only fallback videos are rendered (30s, silent). The final 1:26
  source-excerpt cut with audio is not rendered: source clips are missing from the
  build workspace and YouTube blocks downloads there. Place `video.mp4` in each
  `research/<id>/` folder (gitignored), then run `tools/make_top3_video.py` and
  `tools/make_top3_vertical.py`.
- Still pending before approval: source-video excerpt clearance, review of the
  thumbnail/social cards and final video, then explicit editor approval.

## Next step

- 2026-W51: render the two video cuts, confirm the remaining clearances, get editor approval then post manually: YouTube, TikTok, Instagram Reel, WhatsApp.
- 2026-W49/W50 remain manual-publish items; use their publish kits.
