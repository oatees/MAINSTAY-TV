# Artist Spotlight Package Contract

**Boundary**: Human-reviewed local workflow for preparing and finalizing one artist
spotlight package in the MainStay TV workspace. This is an interaction contract, not
a publishing API specification.

## Inputs

- One selected artist with an existing `Content-data/<artist-name>/` folder (or
  editor-provided materials needed to create the package).
- Exactly three editor-selected, ordered songs for that artist.
- For each song: source audio reference, and either an existing approved video or
  enough material to produce a visualiser from the song audio.
- For each song: voiceover, captions, and graphics (or editor-approved source
  material to prepare them).
- Rights confirmation for every included song, recording, video, image, voiceover,
  graphic, and generated asset.

## Preconditions

- Package status is `draft` or `review` before approval; `approved` before
  finalization.
- All required package fields are present.
- The package contains exactly three distinct song entries with unique positions 1-3.
- Every song entry has a visible visual treatment: `existing_video` or
  `generated_visualiser`.
- Rights for all included materials are explicitly confirmed.
- Spotify Platform data and Spotify Content are absent from package inputs.
- The editor has reviewed the prepared materials and intends to finalize the
  package.

## Interaction

1. Present the selected artist, the three ordered songs, and the available source
   materials found in the artist content folder.
2. For each song, show whether an existing video will be used or a visualiser will
   be made from the song audio; do not hide substitutions.
3. Prepare/review the five required parts per song: source audio, video/visualiser,
   voiceover, captions, and graphics.
4. Do not finalize while any required material or rights confirmation is missing, or
   before explicit editor approval.
5. Save finalized assets under `Content-data/<artist-name>/` and record the output
   location and status.
6. If preparation or finalization fails or is ambiguous, preserve the package and
   record it as `incomplete` with an outcome note.

## Outputs

- **Finalized**: All required assets are saved in the artist content folder and the
  package record shows `finalized` with approval and finalization details.
- **Incomplete**: A required asset or save step failed or could not be confirmed;
  record the reason and keep the package for review.
- **Draft/Review**: Package is not ready for finalization; missing items are
  identified.

## Safety and workflow rules

- Never store secrets or unrelated personal data in package records or notes.
- Do not mark a package `finalized` based only on starting preparation.
- Do not overwrite an existing finalized spotlight package silently; require an
  explicit editor choice before replacing or versioning outputs.
- Do not publish or schedule the package to any platform as part of this contract.
- Do not use Spotify Platform data, Spotify Content, or Spotify-derived rankings as
  selection or asset inputs.
- This contract grants no rights to included music or visual material; the editor
  must confirm rights before approval.
