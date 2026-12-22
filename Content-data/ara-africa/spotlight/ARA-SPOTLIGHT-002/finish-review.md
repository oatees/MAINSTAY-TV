# Finish review - ARA-SPOTLIGHT-002 (inline, degraded)

disposition: ship

Review inputs: the original request (read `specs/002-artist-spotlight/`, write the
script for 3 ordered songs, make the artist-spotlight video with /impeccable); the
locked song order 1 Kalahari Freestyle / 2 Mosetsana / 3 Badimo Ba Mpitsa; artifacts
`Content-data/ara-africa/spotlight/ARA-SPOTLIGHT-002/{script.md,render_spotlight.py,package.json,ara-africa-spotlight-3-songs-3-worlds-1080x1920.mp4}`;
captures: 66 frames sampled across every beat of the final MP4 in
`tmp-verify/final_frames/` (the video is the surface, so frames across the whole
timeline are the viewport set); the direction contract from
`.impeccable/surfaces/ght-ara-spotlight-002-render-spotlight-py-d033a969.md`; craft
floor. No comp: code-led build. PRODUCT.md: absent from this repo, and the surface
brief carries the product truth for this artifact.

## persistence

pass. The surface brief exists and is recorded (`seed: none (pinned)`); DESIGN.md
exists and is the established Blue on Ink world this build inherits. The package is
`review` with `output_location` under the artist content folder, per the contract.
Rendered MP4 present (56,615,179 bytes), probe: 1080x1920, 30 fps, yuv420p bt709,
h264 High + aac LC 48 kHz stereo, 6705 frames, 223.5 s, faststart, -15.6 LUFS /
-0.9 dBFS peak.

## fidelity

Element matrix against the direction contract's OWN-WORLD and STORY (no approved comp):

- TYPE: match - Archivo 900 uppercase captions at 88-46 px, tight tracking, clear
  scale steps against 350 px chapter numerals and the end-card hero.
- MATERIAL: match - real photographic footage as the material; flat fills
  elsewhere; no faked texture.
- GROUND: match - ink #0B1220 with a soft blue wash (peak 12.5%, upper right);
  sampled frames read ink-blue, never warm or slate-grey.
- Chrome: match - soft-blue lockup with blue square, rotated "SPOTLIGHT 002"
  sticker, blue ticker strip, chapter row with blue rule, ghost "TV" in rule tone,
  blue square + @mainstaytv267 footer.
- Edge bar: adaptation - the 14 px left blue bar is a DESIGN.md brand component,
  not a decorative side stripe; kept as the world's signature.
- Caption system: match - blue vertical rule + paper caps with at most one blue
  span per card, inside the y=966-1244 zone, never in the bottom 330 px.
- Chapter cards: match - giant blue number, blue rule, fitted paper title,
  descriptor, ghost TV, on-world.
- End card: match - ranked editor order (not a chart), "HERE TO STAY" sticker,
  hero pair, outro lockup "MAINSTAY. / NEW MUSIC, WITH CONTEXT."
- STORY: match - TV in the field, the gold-to-blue grade drop landing on "turns
  cold blue", the B/W walk into the vintage mic, the press-one-first verdict.
- Media behavior: match - Mosetsana letterboxed (1920x816 source, titles intact),
  Kalahari and Badimo full-bleed, one 2.1 s 0.45x slow-motion pass, one triptych.
- Audio: match - three loudness-matched song beds, no TTS.

## ceiling

reached. Every native device of the world is used (edge bar, sticker, ticker,
chapter row, ghost TV, footer, chapter and end cards) plus two media devices the
brief did not require (slow-motion pass, triptych). Caption motion stays static on
purpose: 110 cards over a moving picture need stillness to stay legible.

## material_fixes

none. Two caption/footage mismatches were caught and fixed during verification
(cold-blue beat now M 45.8; sunset beat now M 155.5), and card03's two-line title
crowding was fixed by a 150 px cap before the final render.

## keep

The footage band as the hero with the ink field around it - the captions and chrome
must never grow into the band or the bottom safe zone.

## Open items (not fixes)

- "This is do or die" is quoted from YouTube auto-captions; confirm the exact line
  before publishing.
- @mainstaytv267 is the vertical-delivery handle; the YouTube cut uses
  @mainstaytv per DESIGN.md.
- Package stays `review` until explicit editor approval.

---

# Finish review - YouTube cut, 1920x1080 (inline, degraded)

disposition: ship

Inputs: same request and locked order; the YouTube artifact
`ara-africa-spotlight-3-songs-3-worlds-1920x1080.mp4` and its renderer
`render_spotlight_youtube.py`; captures: 43 frames across every beat in
`tmp-verify/final_frames_yt/`; the recorded direction contract (inherited from
the surface brief; the horizontal layout adapts its FIRST VIEWPORT, documented in
the renderer docstring); craft floor.

## persistence

pass. DESIGN.md is the established world; the package stays `review` with the
YouTube file recorded under `spotlight.youtube_video`; the footer uses
`@mainstaytv`, the handle DESIGN.md assigns to YouTube. Probe: 1920x1080, 30 fps,
h264 + aac 48 kHz, 6705 frames, 223.5 s, -15.6 LUFS / -0.9 dBFS.

## fidelity

- TYPE: match - same Archivo 900 caption voice, scaled to a 496 px column.
- MATERIAL: match - real footage, flat fills, no faked texture.
- GROUND: match - ink with the soft blue wash, sampled from frames.
- Edge bar: adaptation - 14 px DESIGN.md component, kept full height.
- Ticker: omitted - DESIGN.md scopes the ticker strip to vertical templates;
  the horizontal keeps the chapter row instead. The line still closes the end card.
- Composition: adaptation - left type column / right 1208x680 16:9 footage band,
  mirroring the landscape Top 3 pattern (left type field, right imagery). The
  Mosetsana source is letterboxed in the band, never cropped.
- Cards: adaptation - chapter cards re-composed wide (number left, title right on
  the number's baseline, descriptor on the label line); end card splits hero left
  and ranked editor-order list right.
- STORY: match - same beats, same order, same verdict as the vertical cut.

## ceiling

reached for this surface. The world's horizontal devices are all used (lockup,
sticker, chapter row, caption rule, ghost TV, footer, edge bar, wide cards).

## material_fixes

none. The first pass had the card title colliding with the giant number and the
end-card ghost running into the outro copy; both were fixed before the final
render (title x=560, end-card ghost moved to the right field at 260 px).

## keep

The strict split: captions stay in the left column and never touch the footage
band; the band keeps its 16:9 integrity on every source.

