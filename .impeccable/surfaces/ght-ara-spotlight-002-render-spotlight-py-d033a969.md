---
version: 1
slug: "ght-ara-spotlight-002-render-spotlight-py-d033a969"
primary_target: "Content-data/ara-africa/spotlight/ARA-SPOTLIGHT-002/render_spotlight.py"
related_targets: ["Content-data/ara-africa/spotlight/ARA-SPOTLIGHT-002/script.md"]
---

# Surface brief — ARA AFRICA artist spotlight video (Spotlight 002)

## Scope
One vertical 1080×1920, 30fps, H.264/AAC artist-spotlight video (~3:43.5) built from three real ARA AFRICA music videos, plus its renderer `Content-data/ara-africa/spotlight/ARA-SPOTLIGHT-002/render_spotlight.py`, script `script.md`, and the `review`-status spotlight package files in `Content-data/ara-africa/spotlight/ARA-SPOTLIGHT-002/`. No website or app surface, no publishing.

## Mode
Experience — the viewer watches three songs become three worlds and leaves knowing which song to press first.

## Audience
Ring 5: young South African culture and music fans who want a trusted plug, watching vertical video on a phone, where the bottom of the frame sits under captions and platform UI.

## Job
Make each of ARA AFRICA's three songs legible as its own visual world in the real footage, keep every word readable in the upper two-thirds of the frame, and make the "press Kalahari Freestyle first" verdict feel earned by what was shown.

## Proof
Real footage and audio from `Content-data/ara-africa/research/{hAtj86ln-YY,MpjVgZt7EvU,8PCruxdKVbw}/video.mkv` and `audio.m4a`; rights confirmed by ARA AFRICA in `ARA-SPOTLIGHT-001/package.json`. On-screen claims are limited to what the footage shows (TV in a Kalahari field, the gold-to-cold-blue grade drop in Mosetsana, the black-and-white walk and vintage mic in Badimo Ba Mpitsa). No invented numbers, no chart or streaming claims, no Spotify data. Lyrics quoted only from on-screen text: "This is do or die" (auto-caption, to be confirmed) and "I pray Modimo guide me and help me grow" (burned-in lyric box).

## Constraints
- Locked song order: 1 Kalahari Freestyle, 2 Mosetsana, 3 Badimo Ba Mpitsa.
- Existing Blue on Ink world from `DESIGN.md`: ink `#0B1220`, accent-blue `#3B8CFF`, soft-blue `#9CC4FF`, paper `#F6F8FC`, body `#C7D3E6`, muted `#8395B0`, rule `#22314A`; Archivo 900/700; square corners; no shadows, glows, or hairline flourishes; 14px left blue edge bar; soft-blue lockup with blue square; rotated −4° blue "SPOTLIGHT 002" sticker; blue ticker strip; blue rule; ghost "TV" in rule tone; blue square + `@mainstaytv267` footer.
- Bottom ~330px of the vertical frame stays ink-only (platform UI safe zone); captions and footage stay clear of it.
- Mosetsana source is 1920×816: letterbox inside the ink footage band, never crop its burned-in titles.
- Real footage only; never move assets out of `Content-data/`.
- No TTS: three song-audio beds carry the video while captions carry the script.
- No unattended publishing; package stays `review` until editor approval.

## Direction contract

### THESIS
A vertical street-poster spotlight where the real music video is the hero and the Blue on Ink system frames it like a printed flyer on a dark wall — not a generic streaming lyric-video template with a floating caption box.

### OWN-WORLD
Blue on Ink: ink `#0B1220` ground with a soft-blue wash ≤13%, accent-blue `#3B8CFF` edge bar, sticker and ticker strip, paper `#F6F8FC` Archivo 900 captions with blue highlight spans, soft-blue lockup, rule-tone ghost "TV", blue rule and square handle footer. Square corners, flat fills, no shadows or glows; recognisable with the footage removed.

### STORY
The viewer sees a TV alone in a dry field, follows ARA AFRICA through three visual worlds (a field, a road that turns from gold to cold blue, a black-and-white walk into a vintage mic), and ends with a clear editor's order: press Kalahari Freestyle first, then Mosetsana when the sun drops, then Badimo Ba Mpitsa when the room should go quiet.

### FIRST VIEWPORT
1080×1920 vertical: left 14px blue edge bar; top row with blue square + soft-blue "MAINSTAY TV" lockup and the rotated "SPOTLIGHT 002" sticker; full-width blue ticker strip "NEW MUSIC, WITH CONTEXT · HERE TO STAY"; chapter row with blue rule, tracked label and "ARA AFRICA" / "ARTIST SPOTLIGHT · 3 SONGS · 3 WORLDS"; full-width 1080×608 footage band holding the real TV-in-field footage; below it an 8px blue vertical rule beside the three-line paper caption ("THERE'S A TV STANDING IN THE MIDDLE OF A KALAHARI FIELD."); ghost "TV", blue rule, square `@mainstaytv267` footer; bottom third ink-only.

### FORM
No rolled form — direction pinned whole by the user's words "make an artist spotlight video" with the ordered songs "1.Kalahari freestyle, 2.Mosetsana and 3.Badimo ba mpitsa" in the existing MainStay TV Blue on Ink system. `seed: none (pinned)`.

### FINISH
"unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"

## Open decisions
- Confirm the Kalahari quote "This is do or die" from auto-captions before publishing.
- Confirm `@mainstaytv267` footer for vertical delivery (switch to `@mainstaytv` if this cut also goes to YouTube/Reels as horizontal).
- Editor approval to move the package from `review` to finalized; rights confirmation is already on record from ARA AFRICA.
