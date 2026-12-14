# Thumbnails

Feed thumbnails for the three videos built in this batch. Every image is a real
frame from the artist's own video, pulled fresh by `tools/make_video_thumbnails.py`.
Nothing is generated, painted over or composited from stock.

| Folder | Video | Source | Frame |
|---|---|---|---|
| `ara-africa-5-songs/` | 5 Songs, 5 Moods — ARA AFRICA (3:38 breakdown) | `Content-data/ara-africa/research/hAtj86ln-YY/video.mkv` | 0:14.0 |
| `patrickxxlee-2017/` | This not 2017 — PatricKxxLee (45s) | `research/TYzS7dYQzxo/video.mp4` | 0:44.5 |
| `flow-jones-jr-4sho/` | The verse stole it — Flow Jones Jr., "4Sho" (45s) | `research/kOcDw_soA4w/video.mp4` | 0:34.0 |

Two crops per video:

- `yt-1280x720.png` — YouTube. Left-to-right ink field, brand lockup top-left,
  hairline series tag top-right, blue rule and display type bottom-left. The
  photograph owns the right side, as `DESIGN.md` requires. Type is capped at
  660px wide so the card still reads at 168×92 in the feed.
- `cover-1080x1920.png` — TikTok / Reels / Shorts cover. Ink field, the full
  16:9 frame in a 1080×608 band at y=480 (never a hard vertical crop), artist
  lockup above the band, hook below.

`plate.jpg` in each folder is the extracted source frame, kept so the crop
decisions can be checked without re-running FFmpeg.

## Regenerate

```
python tools/make_video_thumbnails.py              # all three
python tools/make_video_thumbnails.py --only 4sho  # one, by slug substring
```

Edit `CARDS` to change the frame (`at`), the punch-in (`zoom`) or where the
crop sits (`focus`, as a fraction of the scaled image). Delete that card's
`plate.jpg` after changing `at` — the plate is cached.

## Copy

| Card | Display | Label |
|---|---|---|
| ARA AFRICA | 5 SONGS. / 5 MOODS. | ARA AFRICA · ARTIST SPOTLIGHT |
| PatricKxxLee | THIS NOT / 2017 | PATRICKXXLEE · SONG BREAKDOWN |
| Flow Jones Jr. | THE VERSE / STOLE IT | FLOW JONES JR. / 4SHO · SONG BREAKDOWN |

The 4Sho card carries Flow's face, not the guest's: the artist name is what the
feed recognises, and "THE VERSE STOLE IT" over his own record is the question
the cut answers.

## Before publishing

The clips and song audio in both 45s cuts are still pending a rights answer.
Same for the ARA spotlight. See each package's `README.md`.
