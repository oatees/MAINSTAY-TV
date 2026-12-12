---
version: 1
slug: "design-releases-songbird-interlude-tiktok-html"
primary_target: "design/releases/songbird-interlude/tiktok.html"
related_targets: ["design/releases/songbird-interlude/instagram.html","design/releases/songbird-interlude/whatsapp.html","design/releases/songbird-interlude/youtube.html"]
---

# Surface brief — Release promo card (Delah Dube, "Songbird Interlude")

## Scope
Four static, export-ready social promo cards for one Weekly Top 3 release announcement: TikTok 1080×1920, Instagram 1080×1350, WhatsApp 1080×1080, YouTube 1280×720. HTML/CSS lives at `design/releases/songbird-interlude/`, rendered PNGs in `shots/`. No website or app surface.

## Mode
Persuade — the viewer decides to press play and watch the episode.

## Audience
Young South African culture and music fans discovering independent artists through MainStay TV.

## Job
Make one track announcement legible at thumbnail size and recognisably MainStay TV across four native social formats.

## Proof
Real Delah Dube photography from `Content-data/delah/` (copied to `assets/delah-dube.jpg`); real artist name, track title, series name and handle. No invented claims, pricing, metrics, or availability statements.

## Constraints
- Never move assets out of `Content-data/` — the file in `assets/` is a copy.
- No Spotify Platform data, rankings, or account integration.
- No unattended publishing; these are design artifacts, not posts.
- YouTube handle is `@mainstaytv`.
- Chosen direction is the category standard: execute convention at full fidelity, without irony or smuggled quirk.
- Craft bar set by Spotify Wrapped, Boiler Room and OkayAfrica (user-confirmed).

## Direction contract

### THESIS
The category-standard release card: real artist photography under a dark gradient, the track in bold white display type, and a play action below. It refuses novelty for its own sake — it is the arrangement the category ships, executed impeccably.

### OWN-WORLD
Ink `#111827`, paper `#ffffff`, signal blue `#2563eb`, muted blue-tinted slate `#cbd5e1`; Archivo variable (100–900), heavy uppercase display at -0.045em tracking, thin tracked labels, one small square mark. A blue rule, a bordered series tag and a white CTA with a blue play triangle are the whole component language — recognisable with the content removed.

### STORY
The viewer sees Delah Dube's face first, reads artist and track in one glance, understands this is MainStay TV's Weekly Top 3, and acts by pressing "Play on YouTube".

### FIRST VIEWPORT
Full-bleed photograph; brand lockup top-left, bordered "Weekly Top 3" tag top-right; bottom-anchored hero — blue rule, artist name, quoted track, white CTA with play icon, `@mainstaytv`. The landscape YouTube variant builds a left-to-right dark type field so it reads at 168×92px.

### FORM
Category-standard promo card (the standing exit, not a rolled form — no ordered-list position). `seed:571981334635ef0c` (direction round, mode persuade, reroll 0).

### FINISH
"unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"

## Open decisions
- Whether to publish any of these assets (editor approval and rights confirmation required).
- Whether to keep the canon direction as a durable brand commitment in PRODUCT.md.
