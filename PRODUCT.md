# Product

<!-- impeccable:product-schema 1 -->

## Platform

adaptive

Social/video surfaces only — TikTok, Instagram, WhatsApp, and YouTube. No
website or native app exists in this repository. `adaptive` is the closest
supported value: one brand language adapted per social surface, not per OS. Do
not treat this as a website or native app for design purposes. (Confirmed by
the user during init; the `web`/`ios`/`android`/`adaptive` enum does not fully
cover this product.)

## Users

Primary audience (confirmed): young South African culture and music fans, of
any age, who want discovery of independent artists and culture. The solo
creator-editor (Oats-Man) runs MainStay TV end-to-end and is the operator of
this repository's workflow, not the audience.

## Product Purpose

MainStay TV (@mainstaytv on YouTube and Instagram, @mainstaytv267 on TikTok,
MainStay channel on WhatsApp) is an entertainment and culture curation
channel: an editorial identity and publishing platform, not a music channel
with a manager attached. Music and artist promotion are part of its
programming, but it can also curate other stories, media, and moments that fit
its South African point of view. It exists to help its audience discover
independent artists and relevant culture, with context for why something
matters rather than bare reposts. Success means consistent weekly posting,
with the weekly Top-3 series as the anchor ritual inside the broader mix.

## Positioning

Broad culture discovery (confirmed over a Top-3-led or roster-led framing):
one channel brand, one voice across TikTok, Instagram, WhatsApp, and YouTube,
adapted to each format. Curated with context from a South African point of
view; the weekly Top-3 is a music-specific editorial feature within that
broader channel, not the whole identity. The channel is the brand; artists
and sources are programming, not its identity.

## Operating Context

Solo creator operating end-to-end, supported by this repo's local agent
workflow: SQLite database at `agent/mainstay.db` (posts, assets, captions,
analytics, weekly Top-3 packages), schema in `agent/init-db.sql`, media in
`Content-data/<artist-name>/`, Playwright browser publishing where a surface
allows it, and a manual copy-paste guide when a surface blocks automation
(rather than pretending it posted). Cross-platform flow is TikTok →
Instagram Reels/Stories → WhatsApp broadcast announcements. The weekly
YouTube Top-3 workflow is user-triggered
(`specs/001-youtube-top-three/`, `.kiro/hooks/weekly-youtube-top3.json`).

## Capabilities and Constraints

- Surfaces and live handles: TikTok `@mainstaytv267`, Instagram `@mainstaytv`,
  WhatsApp MainStay channel (broadcast-only), and YouTube MainStay TV
  `@mainstaytv` (`brand/youtube/channel-setup.md`, created 2026-12-10 as a
  Brand Account; `@mainstay` was unavailable on YouTube). Some older repo
  files and platform tables still say `@mainstay`; the live handles above are
  the confirmed ones and match the brand graphics kit.
- Current roster is initial programming inventory, not the limit of the
  channel: Delah Dube ("Songbird Interlude") and GOLIDE ("They Talk" ft. Just
  Sam, Dukii, Lawkiid, Mbatha). The roster can grow or change; the DB schema
  and Content-data folders survive such changes intact.
- Never move assets out of `Content-data/`.
- Do not post duplicate content to the same platform within 48 hours.
  WhatsApp is broadcast-only (maximally 2 posts/week per `agent/README.md`);
  TikTok clips under 60 seconds unless a full music video; Instagram Stories
  are for time-sensitive drops.
- Weekly Top 3: exactly three distinct, ordered, editor-selected tracks;
  selection and ordering are editor-provided and must never be calculated from
  streaming/listening data. The YouTube package is the primary destination;
  the editor also prepares matching Top 3 social cards for Instagram, TikTok
  and WhatsApp. Confirmed publication rights for all included media and
  explicit editor approval are required before submission; the editor
  completes the final YouTube publish action (browser-assisted, no YouTube
  API, no unattended public publishing). `published` is recorded only after
  YouTube visibly confirms; failed or uncertain submissions stay
  `rejected`/`unresolved` and are reconciled against the channel before any
  retry. YouTube upload default is Private.
- The Top-3 feature must not access, use, display, or distribute Spotify
  Platform data or Spotify Content, and Spotify-derived rankings are not an
  input. Do not imply external account or listening-history integrations
  exist until implemented and authorized.
- Undecided / not established: any accessibility or inclusion standard;
  words and phrases never to use in the brand voice; whether scheduling is
  fixed (treat as flexible).

## Brand Commitments

- Name and identity: MainStay / MainStay TV; YouTube `@mainstaytv`, Instagram
  `@mainstaytv`, TikTok `@mainstaytv267`, WhatsApp MainStay channel; one name,
  one voice across surfaces. If handles ever change, update the platform
  tables in `agent/README.md` and `agent/init-db.sql` together.
- Voice: street-authentic, energetic, direct, non-corporate, no corporate
  fluff; curatorial — MainStay speaks as the channel, not as an artist-owned
  page. Favourite phrase: "here to stay."
- Competitors tracked for reference: Pigeons and Planes (shorts), The Tswyza
  Show (videos) — reference only, per `brand/about_me/competitors.md`.
- Visual direction (confirmed 2026-12-17): **Blue on Ink**, a street-poster
  identity for young South African culture and music fans. Ink `#0B1220`,
  accent blue `#3B8CFF`, soft blue `#9CC4FF`, paper `#F6F8FC`, one accent only,
  Archivo 900 display paired white with blue, square corners, no shadows, a
  left blue edge bar, rotated blue sticker tags, a ticker strip, a ghost `TV`,
  and the live handle in the footer. It covers the full social kit in
  `brand/graphics/` and the weekly Top 3 cards for YouTube, Instagram, TikTok
  and WhatsApp. `DESIGN.md` holds the tokens and component rules; the Brand
  Direction doc holds the full direction. The earlier navy "category standard"
  look (confirmed 2026-12-11) is superseded; older W49/W50 and release-promo
  assets remain as historical archive.

## Evidence on Hand

- Concept and editorial principles: `vision.md`, `mainstayTV.txt`.
- Operating rules and platform tables: `.kiro/steering/mainstay-agent.md`,
  `agent/README.md`, `agent/init-db.sql`.
- Creator context (dated 2026-12-10): `brand/about_me/who_i_am.md` (audience,
  goals, status: just starting out, under 1k subscribers, inconsistent
  cadence, biggest struggle is consistency/time to create), `how_you_work.md`,
  `voice.md`, `competitors.md`.
- Brand direction: Brand Direction doc (Docs, 2026-12-17); design tokens and
  rules in `DESIGN.md`; kit map and generators in `brand/graphics/README.md`.
  The current kit is Blue on Ink: logos, YouTube banner/avatar/watermark,
  Instagram/TikTok/WhatsApp profile pictures, feed and story templates, TikTok
  cover, WhatsApp status and channel header, highlight covers, and the W51 Top
  3 cards for all socials. W51 cards use real source frames under confirmed
  source-video rights; editor review and package approval are still pending.
- YouTube channel record and approved About copy:
  `brand/youtube/channel-setup.md`; generated channel art in
  `brand/graphics/` (`yt-banner.png`, `yt-avatar.png`, `yt-watermark.png`,
  via `tools/make_youtube_art.py`).
- Weekly Top-3 feature spec, plan, and tasks: `specs/001-youtube-top-three/`.
  First Top-3 episode is not yet published (open checklist item in the
  channel-setup record).
- Media inventory lives in `Content-data/`; posts/assets/analytics in
  `agent/mainstay.db`.
- Absences to not fabricate: no website or app, no testimonials, pricing,
  benchmarks, or published performance claims on hand.

## Product Principles

1. The channel is the brand; artists and sources are programming.
2. Curate with context — explain why a track, story, or moment matters.
3. Keep the weekly Top-3 ritual as an editorial anchor inside a broader
   culture channel; never present it as a data-derived ranking.
4. One voice across surfaces, adapted to each format; street-authentic and
   non-corporate.
5. Human editorial judgment and rights confirmation gate every publication;
   never claim a post or publish succeeded without surface confirmation.
