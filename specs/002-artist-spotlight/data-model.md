# Data Model: Artist Spotlight Package

This model describes the minimum information required by the feature. It does not
prescribe a database migration or implementation code.

## Artist Spotlight Package

Represents one editor-prepared artist showcase package.

| Field | Meaning | Validation |
|---|---|---|
| Package ID | Stable identity for this spotlight package | Unique and non-empty |
| Artist name | Artist being spotlighted | Required; must match the selected artist content folder |
| Artist content folder | Local content location for the artist | Required; must resolve under `Content-data/` |
| Created by / at | Editor identity and creation time | Required |
| Status | Current editorial and preparation state | One of `draft`, `review`, `approved`, `finalizing`, `finalized`, `incomplete` |
| Approved by / at | Editor identity and time of explicit approval | Required before finalization |
| Finalized at | Time package was saved as complete | Required when status is `finalized` |
| Output location | Final saved package location | Required when finalized; must be under the artist content folder |
| Notes | Missing inputs, substitution notes, or failure details | Required for `incomplete`; optional otherwise |

### State transitions

`draft` -> `review` -> `approved` -> `finalizing` -> `finalized`

- Incomplete packages remain `draft` and identify missing fields or clearances.
- An editor may return a `review` package to `draft` for corrections.
- A failed or uncertain preparation/finalization becomes `incomplete`.
- `incomplete` packages require editor review before another attempt.
- A package becomes `finalized` only after all required assets are saved in the
  artist content folder and the result is recorded.

## Song Entry

Represents one editor-selected song in the spotlight package.

| Field | Meaning | Validation |
|---|---|---|
| Package ID | Parent spotlight package | Must reference one package |
| Position | Editorial order | Integer 1-3; unique within package |
| Song title | Song represented | Required |
| Artist name | Performing/credited artist | Required; must belong to the selected package artist |
| Source audio reference | Selected song audio used for the spotlight | Required before review |
| Existing video reference | Existing artist video, if available | Optional; when used, must be an approved existing asset |
| Visual treatment | How the song will be shown | One of `existing_video` or `generated_visualiser` |
| Editorial source | Human-provided note/source for selection | Required; must not use Spotify-derived data |
| Rights confirmed by / at | Editor confirmation that song/recording may be used | Required before package approval |

Each package must have exactly three entries, each with a unique position. Duplicate
song entries are not allowed.

## Spotlight Asset Set

Represents the prepared materials for one song entry.

| Field | Meaning | Validation |
|---|---|---|
| Package ID | Parent spotlight package | Must reference one package |
| Song position | Parent song entry | Must reference one of positions 1-3 in the package |
| Video asset reference | Existing video or generated visualiser output | Required before approval |
| Voiceover reference | Voiceover asset for the song spotlight | Required before approval |
| Captions reference | Captions asset/text for the song spotlight | Required before approval |
| Graphics reference | Graphics asset(s) for the song spotlight | Required before approval |
| Preparation status | Asset readiness | One of `pending`, `ready`, `missing`, `failed` |
| Output path | Saved location for the asset set | Required when finalized; must be under artist content folder |

A song entry is review-ready only when all five required parts are present: source
audio, video/visualiser, voiceover, captions, and graphics.

## Rights Confirmation

Represents rights/usage checks for items included in the package.

| Field | Meaning | Validation |
|---|---|---|
| Package ID | Parent spotlight package | Must reference one package |
| Item reference | Song, recording, video, image, voiceover, graphic, or generated asset | Required |
| Rights status | Whether use rights are confirmed | Must be confirmed before approval |
| Confirmed by / at | Editor and confirmation time | Required when rights are confirmed |
| Notes | Scope or limitation of the confirmation | Optional |

All included media must have confirmed rights. A song entry's recording clearance and
any existing video/graphic source clearance must be represented before approval.

## Relationships

- One **Artist Spotlight Package** belongs to one artist and contains exactly three
  **Song Entries**.
- One **Song Entry** has one **Spotlight Asset Set**.
- One **Artist Spotlight Package** has one or more **Rights Confirmation** records
  covering every included item.
- No entity stores Spotify Platform data, Spotify Content, or Spotify-derived
  rankings.
