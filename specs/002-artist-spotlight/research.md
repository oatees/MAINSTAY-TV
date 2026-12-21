# Research: Artist Spotlight Package

**Date**: 2026-12-13
**Scope**: Resolve design choices needed to plan the minimum artist spotlight workflow.

## Decision: Use the existing agent workflow, local SQLite conventions, and Content-data folders

**Rationale**: The repository already describes a local content-management agent,
has an SQLite schema at `agent/init-db.sql`, stores artist materials under
`Content-data/<artist-name>/`, and uses local Python utilities in `tools/`. The
feature is an on-demand editorial packaging workflow, not a new application.

**Alternatives considered**:

- Add a standalone web application or service: rejected because the requested
  feature is one editor's local workflow and no such application exists here.
- Add a new database or replace SQLite: rejected because the existing schema is
  the established local record of posts, artists, and reports.
- Store outputs outside `Content-data/`: rejected because the creator specified
  the artist content folder as the destination and existing assets already live
  there.

## Decision: Make the spotlight package local-only and editor-controlled (no publishing)

**Rationale**: The creator specified that the job is done when the spotlight
package is sitting in `Content-data/`. This is different from Top 3, which ends at
YouTube publication. Keeping this feature local avoids platform credentials,
publishing risk, and scope creep into TikTok/Instagram/WhatsApp/YouTube delivery.

**Alternatives considered**:

- Add direct publishing to one or more platforms: rejected for this release;
  publishing is a separate step with different approvals and platform constraints.
- Add scheduling/export handoff to the posting workflow: deferred; the package can
  be used by later workflows once it exists in `Content-data/`.

## Decision: Select the visual treatment per song from available materials

**Rationale**: The creator stated "song video - if no, generated visualiser from
song" and "same as top 3 looks at their videos and works on correspondingly". The
workflow must inspect the selected artist's available materials and choose the
treatment per song: use an existing approved video when present; otherwise produce
or select a visualiser made from the song audio. The choice must be visible to the
editor before approval.

**Alternatives considered**:

- Always require a finished video: rejected because it blocks spotlight packages
  for songs that only have audio.
- Always generate a visualiser: rejected because it ignores usable existing videos
  and wastes editorial material.
- Automatically source videos from external platforms: rejected because rights and
  provenance would be unclear.

## Decision: Treat "5 sources/components" as five package parts per song

**Rationale**: The creator listed five parts in conversation (song video or
visualiser, voiceover, captions, graphics) and also confirmed three songs. The spec
records this as three song entries, each with a five-part asset set: source audio,
video/visualiser, voiceover, captions, and graphics. This keeps the package
reviewable and testable.

**Alternatives considered**:

- Interpret "5 sources" as five external data sources: rejected because no sources
  were named and the creator's examples were content parts.
- Treat voiceover/captions/graphics as optional: rejected because the creator
  explicitly listed them as part of the finished spotlight.

## Decision: Use editorial selection; do not rank songs by platform data

**Rationale**: Like Top 3, song choice and order are editor-provided. The feature
must not calculate rankings from streaming/listening data, and no Spotify data or
content may be used.

**Alternatives considered**:

- Rank songs by streaming metrics or social performance: rejected as outside scope
  and incompatible with the Spotify-free boundary.
- Auto-pick songs from folder contents: rejected because the editor owns the
  editorial selection.

## Decision: Require rights confirmation, explicit approval, and visible incomplete status

**Rationale**: The package may include audio, existing video, generated visuals,
voiceover, captions, and graphics. Publication rights and usage permission are not
implied by file presence. Finalization must be explicit, and partial/uncertain
preparation must not be presented as ready.

**Alternatives considered**:

- Assume local files are cleared: rejected because local availability does not
  establish rights.
- Mark partial output as ready with warnings only: rejected because it creates
  ambiguous handoff state.

## Resolved technical unknowns

- **Application type**: Existing local agent workflow, not a web or mobile app.
- **Storage**: Existing local SQLite database for records; `Content-data/<artist-name>/`
  for finalized package assets.
- **Publishing integration**: None in this release.
- **Asset selection rule**: Existing approved video when available; otherwise
  visualiser made from song audio.
- **Song ranking source**: Editor selection only; no streaming analytics.
- **Testing approach**: Manual workflow acceptance checks and local record/file
  validation; no product test framework exists today.
