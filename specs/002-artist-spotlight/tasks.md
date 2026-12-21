# Tasks: Artist Spotlight Package

**Input**: Design documents from `/specs/002-artist-spotlight/`

**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md),
[research.md](./research.md), [data-model.md](./data-model.md),
[contracts/](./contracts/), [quickstart.md](./quickstart.md)

**Tests**: The specification does not request automated tests. Validate the
implemented workflow using the manual scenarios in `quickstart.md`.

## Phase 1: Setup

**Purpose**: Project initialization and basic structure.

No separate setup task is needed: the feature extends existing agent guidance,
JSON hooks, SQLite schema, and `Content-data/` conventions without adding a
runtime, dependency, or project.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Add persistent records required by the artist spotlight workflow.

- [X] T001 Add `artist_spotlight_packages`, `artist_spotlight_song_entries`, `artist_spotlight_asset_sets`, and `artist_spotlight_rights_confirmations` tables to `agent/init-db.sql`; enforce the data-model constraints: unique non-empty package ID; required artist name and artist content folder that must resolve under `Content-data/`; required created-by/created-at; package status in `draft`, `review`, `approved`, `finalizing`, `finalized`, or `incomplete`; approved-by/approved-at required before finalization; finalized-at and output location (under the artist content folder) required when status is `finalized`; notes required for `incomplete`; each song entry has a parent package, required song title, required artist name belonging to the selected package artist, required source audio reference, optional existing video reference, visual treatment in `existing_video` or `generated_visualiser`, required non-Spotify editorial source, and rights-confirmed-by/at required before package approval, with a unique position per package constrained to integer 1-3 and exactly three entries per package before approval; each asset set references one package and one song position 1-3 and requires video/visualiser, voiceover, captions, and graphics references before approval, preparation status in `pending`, `ready`, `missing`, or `failed`, and output path under the artist content folder when finalized; each rights confirmation references one package and one required item reference with confirmed status plus confirmed-by/at before approval; do not store secrets or unrelated personal data

**Checkpoint**: The existing database initialization script creates all spotlight
package records without changing existing table behavior.

---

## Phase 3: User Story 1 - Prepare an artist spotlight package (Priority: P1) ðŸŽ¯ MVP

**Goal**: Allow an editor to prepare and review a complete, rights-cleared
three-song artist spotlight package on demand, using existing video when available
or a visualiser made from song audio when not, and save the finalized package in
the artist's `Content-data/` folder.

**Independent Test**: Follow all scenarios in
`specs/002-artist-spotlight/quickstart.md`. Confirm a valid one-artist/three-song
package can be reviewed and approved; songs with an existing approved video keep
that video while songs without one use a visualiser made from the song audio;
incomplete rights/materials block approval; incomplete/uncertain preparation is
never reported as finalized; finalized outputs are saved under
`Content-data/<artist-name>/`; and no platform publishing or Spotify-derived input
occurs.

### Implementation for User Story 1

- [X] T002 [P] [US1] Create the user-triggered artist spotlight workflow in `.kiro/hooks/artist-spotlight-package.json`; have the editor provide one artist and exactly three distinct ordered songs with non-Spotify editorial sources, confirm source audio/video/material availability by inspecting `Content-data/<artist-name>/`, select `existing_video` when an approved video exists or `generated_visualiser` when it does not, collect/confirm voiceover, captions, and graphics for each song, keep incomplete packages in `draft` and identify missing fields or clearances, present the visual-treatment choice per song for review, require explicit editor approval before finalization, save finalized assets under `Content-data/<artist-name>/` and record status/output location, record failed/uncertain preparation as `incomplete` without claiming ready, require an explicit editor choice before overwriting an existing finalized package, and never publish to any platform or accept Spotify Platform data/Spotify Content
- [X] T003 [P] [US1] Update `.kiro/steering/mainstay-agent.md` with the artist spotlight scope and safety rules: the package is editor-provided and on demand (not weekly and not ranked by streaming/listening data); this feature must not access, use, display, or distribute Spotify Platform data or Spotify Content; require confirmed rights and explicit approval before finalization; use existing artist video when available and otherwise use a visualiser made from song audio with the substitution visible to the editor; save finalized output under `Content-data/<artist-name>/`; do not publish/schedule to YouTube, TikTok, Instagram, WhatsApp, or any other platform; and never treat an incomplete or uncertain preparation as finalized
- [X] T004 [P] [US1] Update `agent/README.md` to document the local artist spotlight workflow, its user-triggered entry point `.kiro/hooks/artist-spotlight-package.json`, the one-artist/three-song and rights-confirmation requirements, the existing-video-or-visualiser rule, the `Content-data/<artist-name>/` output location, and the incomplete/no-overwrite rules without removing existing platform instructions

**Checkpoint**: An editor can independently prepare, approve, and finalize one valid
artist spotlight package while incomplete or uncertain cases remain blocked or
unresolved, and no platform publish action occurs.

---

## Phase 4: Polish & Cross-Cutting Concerns

**Purpose**: Validate the complete workflow and verify the feature boundary.

- [X] T005 Run the manual acceptance scenarios in `specs/002-artist-spotlight/quickstart.md` against the implemented workflow and initialized local database; verify the one-artist/exactly-three-song rule, existing-video vs. visualiser selection, required-field and rights gates, explicit approval, local `Content-data/<artist-name>/` output, incomplete/uncertain handling, no-overwrite protection, and no-publishing/Spotify-free boundaries; record any unmet scenario in `specs/002-artist-spotlight/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No separate setup task; no new runtime or dependency is
  required.
- **Foundational (Phase 2)**: T001 must complete before the workflow uses package
  persistence.
- **User Story 1 (Phase 3)**: Depends on T001. T002 implements the workflow;
  T003 and T004 can proceed in parallel with T002 because they modify separate
  guidance files.
- **Polish (Phase 4)**: T005 depends on T001-T004.

### User Story Dependencies

- **User Story 1 (P1)**: Starts after T001. No other user stories or feature
  dependencies exist.

### Within User Story 1

- Create the database tables before implementing the workflow that reads and
  writes package state.
- T003 and T004 may run in parallel with T002; they change separate files and
  take their scope directly from the feature spec and contract.
- Complete T002-T004 before running T005.

### Parallel Opportunities

- After T001, T002, T003, and T004 can be handled concurrently because they
  modify separate files.
- T005 is a final validation task and is not parallelizable with implementation.

---

## Parallel Example: User Story 1

```text
After T001:
Task: Implement the user-triggered artist spotlight workflow in .kiro/hooks/artist-spotlight-package.json (T002)
Task: Add artist spotlight policy and review guidance in .kiro/steering/mainstay-agent.md (T003)
Task: Document the editor workflow in agent/README.md (T004)
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete T001 to establish package persistence.
2. Complete T002-T004 to deliver the editor workflow, policy boundary, and
   operator instructions.
3. Complete T005 using real local artist materials and the manual quickstart.
4. Do not expand the MVP to platform publishing, Spotify inputs, automatic song
   ranking, or multi-artist compilations.

### Incremental Delivery

There is one user story. Deliver it as a complete increment after its database
prerequisite, and do not start a separate publishing/scheduling feature without a
distinct scope and review.

---

## Notes

- `[P]` marks tasks that can be performed in parallel on separate files.
- `[US1]` maps story tasks to User Story 1 in `spec.md`.
- No automated test tasks are included because the feature specification does
  not request them and the project has no established product test runner.
- This feature mirrors the 001 workflow shape (editor-controlled package, rights
  gate, explicit approval, recorded status) but ends at local `Content-data/`
  output rather than YouTube publication.

