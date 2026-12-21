# ARA AFRICA shorts — locked segment plan

All source windows below were verified frame-by-frame from
`research/<id>/video.mkv` (extraction sheets in `tmp-verify/`).

Rules applied:
- Every segment carries its own audio at a matching offset (`video_offset` /
  `audio_offset` in `render_shorts.py`). Where a segment shows lips, offsets
  are equal (perfect sync). Where a segment is lip-free (titles, wides, CRT
  screens, aerials), audio runs as a continuous bed underneath.
- Audio jumps only land on hard cuts / song changes.
- No source window is reused inside the same reel.
- First frame of every reel matches its proposed thumbnail.

## 3-songs-3-moods-45s (ends 0:58)

| reel | shot | source (video = audio) | why |
|------|------|------------------------|-----|
| 0:00–0:11 | Mosetsana golden-hour titles | M 0:00–0:11 | first frame = golden title (thumbnail) |
| 0:11–0:17 | Kalahari TV in field | K 0:00–0:06 | "A TV. A field." + burned KALAHARI FREESTALE title |
| 0:17–0:22 | red beanie face | K 0:12–0:17 | "A red beanie." — lip-synced (identity) |
| 0:22–0:26 | gold titles again | M 0:11–0:15 | "Golden glow..." |
| 0:26–0:38 | road -> grade drop -> blue road + dark trees | M 0:16–0:28 | source drop at M 0:16 = reel 0:26, lands on "then the screen turns cold blue"; road cut at M 0:25 = reel 0:35 ("You hear the switch") |
| 0:38–0:44 | Badimo walk | B 0:02–0:08 | "walks in. Bucket hat, shades, dirt path" (source card ends ~0:01.7) |
| 0:44–0:53 | dark -> mic -> title box -> performance | B 0:08–0:17 | "No warning. Just pressure." |
| 0:53–0:58 | Mosetsana sunset | M 0:02:35–0:02:40 (155–160) | warm sign-off |

Audio: M 0–11 | K 0–6, 12–17 (6s skip on the cut) | M 11–15, 16–28 |
B 2–17 (contiguous) | M 155–160. Only within-song skip is K 6->12, on a cut.

## kalahari-freestyle-45s (ends 0:35) — curiosity/prop angle

| reel | shot | video offset | audio offset |
|------|------|--------------|--------------|
| 0:00–0:06 | TV in field (hook) | K 0 | K 2 (bed) |
| 0:06–0:10 | TV + walk-past legs | K 19 | K 8 (bed) |
| 0:10–0:16 | red beanie face (song ID) | K 12 | K 12 (identity, synced) |
| 0:16–0:21 | CRT with figure inside | K 90 | K 18 (bed) |
| 0:21–0:25 | aerial top-down | K 52 | K 23 (bed) |
| 0:25–0:30 | CRT reflection (no signal) | K 76 | K 27 (bed) |
| 0:30–0:35 | face outro | K 84 | K 84 (identity, synced) |

Audio bed K 2–32 continuous through reel 0:30, then jump to K 84 on the
outro cut. One jump total; lip shot at 0:10 is frame-synced by bed design
(reel 0:10 -> source 12).

## mosetsana-45s (ends 0:41) — then-vs-now light angle

| reel | shot | source (video = audio) |
|------|------|------------------------|
| 0:00–0:02 | gold title | M 0:00–0:02 |
| 0:02–0:08 | cold blue dusk (hook turn) | M 0:40–0:46 (jump on the gold->blue cut) |
| 0:08–0:13 | same dusk shot continues | M 0:46–0:51 (contiguous, no jump) |
| 0:13–0:18 | gold titles | M 0:10–0:15 (jump on beat cut) |
| 0:18–0:22 | THE source grade drop + blue road | M 0:16–0:20 (15->16 across the cut = the drop, mid-sentence) |
| 0:22–0:26 | same road continues | M 0:20–0:24 (contiguous) |
| 0:26–0:30 | gold field | M 0:30–0:34 (jump on cut) |
| 0:30–0:36 | dusk wides | M 1:02–1:08 (jump on cut) |
| 0:36–0:39 | warm face close-up under the CTA | M 2:26–2:29 (146–149, identity) |
| 0:39–0:41 | sunset sign-off | M 2:35–2:37 (155–157, jump on the cut) |

All identity (video = audio) => every lip shot synced; 7 jumps, all on cuts.
(Outro re-cut after frame verification: M 144–145 are dusk wides, so the
face window starts at M 146 and the last 2s jump to the M 155 sunset.)

## badimo-ba-mpitsa-45s (ends 0:40) — attitude angle

| reel | shot | source (video = audio) |
|------|------|------------------------|
| 0:00–0:35 | walk -> dark -> mic -> sustained take | B 0:02–0:37 (identity, one continuous run) |
| 0:35–0:40 | source title box under outro | B 1:46–1:51 (106–111, jump on cut) |

First frame = walk (source card skipped: starts at 0:02).
Reel 0:06 = source 0:08 (dark lands on "The frame goes dark").
Reel 0:11–0:12 = source title box while the song ID line plays.
Visual rhythm inside the long take comes from the popping lyric boxes
and caption changes — matches the "one mic, one take" line.

## Verified source maps (evidence)

- Kalahari: TV 0:00–0:06 (burned title from ~0:02), cane walk 0:06–0:12
  (AMTRA text 0:09–0:11), face closeups 0:12–0:18, TV+legs 0:19–0:22
  (ARA AFRICA text 0:20–0:22), aerial 0:23–0:24 and 0:52–0:56,
  profile/performance 0:25–0:49, CRT reflection 0:76–0:79, beanie 0:80–0:83,
  face 0:84–0:89, CRT-with-figure 0:90–0:95.
- Mosetsana: gold titles 0:00–0:15 (ARA AFRICA 0:00–0:03, AMTRA 0:12–0:15),
  grade drop between 0:15 and 0:16, blue road 0:16–0:24, tree 0:25–0:28,
  gold field 0:29–0:39, dusk block 0:40–0:51, dusk wides 0:54–1:08,
  mixed blue/gold wides to 2:20, warm close-up 2:24–2:29, sunset 2:30+.
- Badimo: studio card 0:00–~0:01.7, walk 0:02–0:07, near-black 0:08,
  mic wide 0:09–0:11, dark 0:12, title box 0:13–0:14, sustained mic take
  0:14–2:04 with lyric boxes popping (~0:20, 0:23, 0:26, 0:29, 0:38, 0:41,
  0:44...), title box again 1:44–2:00, end credits 2:04+.

Rendered by `render_shorts.py` (same caption system as
`spotlight/ARA-SPOTLIGHT-001/render_motion.py`: Archivo 900 uppercase,
blue rule, bottom-aligned at y=1700, blurred backdrop, 1080x1920).
Local files only — no publishing.
