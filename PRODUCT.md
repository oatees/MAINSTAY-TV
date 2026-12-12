# Product

<!-- impeccable:product-schema 1 -->

## Platform

social/video only — TikTok, Instagram, WhatsApp, and YouTube. No website or
native app exists in this repository; do not treat this as `web` for design
purposes. (Confirmed by the user during init; the `web`/`ios`/`android`/
`adaptive` enum does not cover this product.)

## Users

Primary audience (confirmed): young South African culture and music fans, of
any age, who want discovery of independent artists and culture. The solo
creator-editor (Oats-Man) runs MainStay TV end-to-end and is the operator of
this repository's workflow, not the audience.

## Product Purpose

MainStay (@mainstay; MainStay TV on YouTube) is an entertainment and culture
curation channel: an editorial identity and publishing platform, not a music
channel with a manager attached. Music and artist promotion are part of its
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

- Surfaces and handles: TikTok `@mainstay`, Instagram `@mainstay`, WhatsApp
  MainStay channel (broadcast-only), YouTube MainStay TV `@mainstaytv`
  (`brand/youtube/channel-setup.md`, created 2026-12-10 as a Brand Account;
  `@mainstay` was unavailable on YouTube). Some older repo files still say
  `@mainstay` for YouTube — the channel-setup record is the confirmed one.
- Current roster is initial programming inventory, not the limit of the
  channel: Delah Dube ("Songbird Interlude") and GOLIDE ("They Talk" ft. Just
  Sam, Dukii, Lawkiid, Mbatha). The roster can grow or change; the DB schema
  and Content-data folders survive such changes intact.
- Never move assets out of `Content-data/`.
- Do not post duplicate content to the same platform within 48 hours.
  WhatsApp is broadcast-only (maximally 2 posts/week per `agent/README.md`);
  TikTok clips under 60 seconds unless a full music video; Instagram Stories
  are for time-sensitive drops.
- Weekly Top 3 (YouTube-only): exactly three distinct, ordered,
  editor-selected tracks; selection and ordering are editor-provided and must
  never be calculated from streaming/listening data. Confirmed publication
  rights for all included media and explicit editor approval are required
  before submission; the editor completes the final YouTube publish action
  (browser-assisted, no YouTube API, no unattended public publishing).
  `published` is recorded only after YouTube visibly confirms; failed or
  uncertain submissions stay `rejected`/`unresolved` and are reconciled
  against the channel before any retry. YouTube upload default is Private.
- The Top-3 feature must not access, use, display, or distribute Spotify
  Platform data or Spotify Content, and Spotify-derived rankings are not an
  input. Do not imply external account or listening-history integrations
  exist until implemented and authorized.
- Undecided / not established: any accessibility or inclusion standard;
  words and phrases never to use in the brand voice; whether scheduling is
  fixed (treat as flexible).

## Brand Commitments

- Name and identity: MainStay / MainStay TV; handle `@mainstay` on TikTok and
  Instagram, `@mainstaytv` on YouTube; one name, one voice across surfaces.
  If handles ever change, update the platform tables in `agent/README.md`
  and the header/seed comments in `agent/init-db.sql` together.
- Voice: street-authentic, energetic, direct, non-corporate, no corporate
  fluff; curatorial — MainStay speaks as the channel, not as an artist-owned
  page. Favourite phrase: "here to stay."
- Competitors tracked for reference: Pigeons and Planes (shorts), The Tswyza
  Show (videos) — reference only, per `brand/about_me/competitors.md`.
- Visual direction for release-promo cards (confirmed 2026-12-11): the category
  standard — real artist photography over a dark gradient, bold white display
  type, a play action, and signal blue `#2563eb` as the single accent. Execute
  convention at full fidelity, without irony or smuggled quirk. Craft bar set
  by Spotify Wrapped, Boiler Room and OkayAfrica. First built in
  `design/releases/songbird-interlude/`.

## Evidence on Hand

- Concept and editorial principles: `vision.md`, `mainstayTV.txt`.
- Operating rules and platform tables: `.kiro/steering/mainstay-agent.md`,
  `agent/README.md`, `agent/init-db.sql`.
- Creator context (dated 2026-12-10): `brand/about_me/who_i_am.md` (audience,
  goals, status: just starting out, under 1k subscribers, inconsistent
  cadence, biggest struggle is consistency/time to create), `how_you_work.md`,
  `voice.md`, `competitors.md`.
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
