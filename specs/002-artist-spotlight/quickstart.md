# Quickstart: Validate Artist Spotlight Package

This is a manual acceptance guide for the agent workflow. The repository
does not currently provide a product test runner or automated package-generation
integration. Do not use uncleared media.

## Prerequisites

- Access to a local copy of the repository and its existing SQLite database setup.
- One artist folder under `Content-data/` (for example `Content-data/GOLIDE/`).
- Five editor-selected, non-duplicate songs for that artist.
- Source audio for each selected song.
- For at least one song, an existing artist video; for at least one song, no
  existing video (to validate visualiser fallback).
- Voiceover, captions, and graphics material (or editor-approved inputs for them)
  for each song.
- Rights confirmation for every song, recording, video, image, voiceover, graphic,
  and generated asset.
- No Spotify Platform access, Spotify Content, or Spotify-derived ranking data.

## Validation scenarios

### 1. Prepare a valid artist spotlight package

1. Ask the agent to prepare an artist spotlight package for the selected artist.
2. Supply exactly three ordered songs, required assets/inputs, and rights
   confirmations.
3. Review the package before approval.

**Expected**: The package contains the same three songs in the supplied order and
all required parts per song (source audio, video/visualiser, voiceover, captions,
graphics). Status remains reviewable until explicit approval.

### 2. Verify existing-video vs. visualiser selection

1. Include at least one song with an existing approved video in the artist's
   content materials.
2. Include at least one song with no existing approved video.
3. Prepare the package.

**Expected**: Songs with an approved existing video use that video. Songs without
an approved existing video use a visualiser made from the song audio. The
substitution is visible before approval.

### 3. Verify incomplete package is blocked

1. Repeat package preparation with only four songs, or omit one required asset or
   rights confirmation.
2. Attempt to approve/finalize the package.

**Expected**: Approval/finalization is blocked, the missing requirement is
identified, and no finalized package is recorded.

### 4. Verify incomplete/uncertain preparation handling

1. Simulate a missing source file, failed asset preparation, or an interrupted save.
2. Check the package state and output folder.

**Expected**: The package is recorded as `incomplete` (or remains draft/review), never
as `finalized` without confirmation. Existing finalized outputs are not silently
overwritten.

### 5. Verify the no-publishing and Spotify boundary

1. Confirm the workflow completes at the local content folder.
2. Attempt to provide Spotify metadata, artwork, preview audio, recordings,
   Platform data, or Spotify-derived rankings as package inputs.

**Expected**: No platform publish/schedule action occurs. Spotify-derived inputs
are refused; the feature remains local and Spotify-free.

## Local record and file validation

After implementation adds package persistence, verify that the local record
contains one artist, exactly three unique song positions, all required rights and
approval details, and one consistent final status. Verify finalized assets are saved
under `Content-data/<artist-name>/` and that incomplete attempts cannot be silently
marked finalized.

## Validation record (2026-12-13)

- Automated smoke check (local): `agent/init-db.sql` executed successfully via Python `sqlite3` on a temp DB; `artist_spotlight_*` tables created; happy-path insert/approve/finalize flow succeeded; artist-mismatch trigger blocked invalid song entry; `.kiro/hooks/artist-spotlight-package.json` parsed as valid JSON.
- Not run (manual workflow still required): full agent-driven quickstart scenarios 1-5 (editor review flow, real asset preparation/visualiser fallback, rights-confirmation UX, incomplete save handling, and end-to-end Content-data output). No unmet scenario recorded from automated checks; manual acceptance remains pending.
