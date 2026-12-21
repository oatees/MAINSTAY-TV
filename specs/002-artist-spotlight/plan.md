# Implementation Plan: Artist Spotlight Package

**Branch**: `002-artist-spotlight` | **Date**: 2026-12-13 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/002-artist-spotlight/spec.md`

## Summary

Add a minimal, editor-controlled artist spotlight workflow to the existing MainStay TV
agent. The editor selects one artist and exactly three ordered songs at any time,
reviews the available source materials, confirms rights, and prepares a spotlight
package. For each song, the package uses an existing artist video when one is
available; otherwise it uses a visualiser made from the song audio. Each song entry
includes the video or visualiser, a voiceover, captions, and graphics. The finalized
package is saved under the artist's `Content-data/` folder. This feature does not
publish to any platform and follows the same workflow shape as the YouTube Top 3
feature (editor selection, rights gate, explicit approval, recorded status).

## Technical Context

**Language/Version**: No product runtime or implementation language is established;
the existing project consists of agent instructions, JSON workflow configuration,
Python utility scripts in `tools/`, and a SQLite schema.

**Primary Dependencies**: Existing agent workflow, local filesystem access to
`Content-data/`, existing Python media tools in `tools/` (where applicable for
graphics/video preparation), and SQLite database conventions. No new runtime
dependency is planned.

**Storage**: Existing SQLite database at `agent/mainstay.db`; update its schema
definition in `agent/init-db.sql` if implementation requires persistent package
records. Finalized spotlight assets are saved under `Content-data/<artist-name>/`.

**Testing**: Manual acceptance scenarios and local record/file validation; the
repository currently has no product test runner or automated test suite.

**Target Platform**: MainStay TV's local agent workflow on the editor's desktop.

**Project Type**: Agent-driven content workflow; not an existing web application
or standalone service.

**Performance Goals**: One review-ready spotlight package per run; editor
preparation should take no more than fifteen minutes for at least four of five
representative editors when required source materials are available (SC-002).

**Constraints**: One artist per package; exactly three editor-selected distinct
songs; rights confirmation and explicit review before finalization; no platform
publishing; Spotify-free; do not claim ready/finalized without confirmed package
completion; preserve incomplete/uncertain packages for review.

**Scale/Scope**: One package at a time, one editor, one artist, three song entries,
and the existing local agent/database/content-folder workflow.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Pre-research**: The repository's constitution file is still the unfilled
  template. It defines no project-specific principles or gates to evaluate. No
  conflicts can be identified, but formal constitutional compliance cannot be
  certified until the constitution is completed.
- **Scope and safety**: The plan follows the spec's artist-focused, no-publishing
  scope, requires editor rights confirmation and approval, and excludes Spotify
  access and content. No unjustified scope expansion or known policy conflict is
  introduced.
- **Gate result**: Proceed with planning; constitution compliance remains
  unverified because the governing principles are not yet defined. Resolve the
  constitution before implementation if project governance requires a formal pass.

## Project Structure

### Documentation (this feature)

```text
specs/002-artist-spotlight/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── spotlight-package.md
└── tasks.md              # Phase 2 output (/speckit-tasks); not created here
```

### Existing project surfaces

```text
agent/
├── README.md              # Agent workflow and supported platforms
├── init-db.sql            # SQLite schema and seed data
├── reports/
├── schedules/
└── screenshots/
.kiro/
├── hooks/                 # Existing agent-triggered workflows
└── steering/              # Agent behavior and platform constraints
Content-data/              # Existing artist media assets; spotlight outputs land here
tools/                     # Existing local media/utility scripts
```

**Structure Decision**: Keep this feature in the existing local agent workflow,
SQLite schema, content folders, and agent guidance surfaces. Do not introduce a web
application, service, or new source-code project. The package-preparation boundary is
a human-reviewed local workflow described in `contracts/spotlight-package.md`; no
publishing API contract is needed because this feature does not publish.

## Constitution Check (Post-Design)

- The design introduces no new services, external data sources, or publishing
  destinations.
- The package model enforces the one-artist/three-song limit and captures rights and
  approval before finalization.
- The preparation contract leaves final approval with the editor and distinguishes
  finalized packages from incomplete or uncertain outcomes.
- Existing-video vs. visualiser selection is explicit and reviewable per song entry.
- The Spotify NO-GO boundary remains explicit, consistent with 001.
- **Gate result**: No new conflict identified. Formal constitution compliance
  remains unverified because `.specify/memory/constitution.md` is an unfilled
  template.

## Complexity Tracking

No constitution violations are being accepted. No additional application, service,
or abstraction is proposed.
