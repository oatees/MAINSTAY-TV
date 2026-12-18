# MainStay TV — Brand Graphics Kit

Generated for Instagram, TikTok, WhatsApp and YouTube. Blue-on-ink identity: ink `#0B1220`, accent blue `#3B8CFF`, soft blue `#9CC4FF`, Archivo type. Handles: `@mainstaytv` (Instagram, YouTube, WhatsApp) and `@mainstaytv267` (TikTok).

## Files

| File | Size | Use |
|------|------|-----|
| logo-wordmark.png/.svg | 1200×400 | Channel logo (horizontal) |
| logo-monogram.png/.svg | 1080×1080 | App icon / avatar base |
| profile-ig.png | 1080×1080 | Instagram profile picture |
| profile-tiktok.png | 1080×1080 | TikTok profile picture |
| profile-whatsapp.png | 1080×1080 | WhatsApp profile picture |
| ig-feed-post.png | 1080×1080 | Instagram feed post template |
| ig-story.png/.svg | 1080×1920 | Instagram Story / Reel cover |
| tiktok-cover.png | 1080×1920 | TikTok video cover |
| wa-status.png | 1080×1920 | WhatsApp Status image |
| wa-broadcast-header.png/.svg | 1910×1000 | WhatsApp Channel banner |
| yt-banner.png | 2560×1440 | YouTube channel banner (1546×423 centre safe area) |
| yt-avatar.png | 800×800 | YouTube profile picture |
| yt-watermark.png | 150×150 | YouTube video watermark (transparent) |
| highlight-*.png/.svg | 1080×1080 | Instagram Highlight covers (Top 3, Artists, Drops, Culture) |
| yt-top3-2026-W49.png | 1280×720 | YouTube Top 3 thumbnail (week 49, one per episode) |
| yt-top3-2026-W51.png | 1280×720 | YouTube Top 3 thumbnail — W51, real-frame triptych in editor order |
| ig-top3-2026-W51.png | 1080×1350 | Instagram Top 3 feed card — W51, real-frame triptych |
| tiktok-top3-2026-W51.png | 1080×1920 | TikTok Top 3 cover — W51, real-frame triptych |
| whatsapp-top3-2026-W51.png | 1080×1080 | WhatsApp Top 3 preview — W51, real-frame triptych |
| short-cover-crash-out-like-ye-2026-W51.png | 1080×1920 | Gino Luka — “Crash Out Like Ye” companion-short cover (real frame @ 0:36.5) |
| short-cover-time-oclock-2026-W51.png | 1080×1920 | MACK. — “Time O’clock” companion-short cover (real frame @ 0:04.5) |
| short-cover-deep-in-my-heart-2026-W51.png | 1080×1920 | ZIS & The Curator — “Deep In My Heart” companion-short cover (real frame @ 0:08.0) |

PNGs are ready to upload. SVGs are editable in Graphite (File → Import). The SVG files use Archivo where available and fall back to Arial Black / Arial.

### W51 real-frame cards

The W51 Top 3 cards and short covers use real source frames, extracted with
ffmpeg (`imageio_ffmpeg`) from the cleared research clips and cached in
`.tools_cache/w51_graphics/` (gitignored). Source clips are gitignored too:

- Gino Luka: `research/bSFHXYu2Rnk/video.mp4` @ 0:36.5
- MACK.: `research/31NhhaS12DU/video.mp4` @ 0:04.5
- ZIS & The Curator: `research/cxVWKLM7QjA/video.mp4` @ 0:08.0

The Top 3 triptych reads left to right in editor order (01 Gino Luka, 02 MACK.,
03 ZIS & The Curator). Short covers pair the artist's real frame with a short
poster line, the Blue on Ink lockup, `WEEK 51` sticker, blue rule, ghost `TV`
and both handles in the footer (`@mainstaytv · @mainstaytv267`). No generated
or stock artist imagery is used.

## Editing in Graphite

1. Open https://editor.graphite.art/
2. File → Import → select any `.svg` from this folder
3. Adjust text, colors, layout; Export (File → Export) to PNG at the target size

## Regenerating

- PNGs: `python3 tools/make_graphics.py`
- YouTube avatar, banner and watermark: `python3 tools/make_youtube_art.py`
- SVGs: `python3 tools/make_svgs.py`
- Weekly Top 3 cards for YouTube, Instagram, TikTok and WhatsApp: `python tools/make_top3_social_graphics.py` (edit `WEEK`, `DISPLAY_WEEK`, `TRACKS` and `FRAMES` first; `--only youtube|instagram|tiktok|whatsapp` renders one surface). The W51 run overwrote the four W51 cards with real-frame triptychs.
- Companion-short covers (1080×1920): `python tools/make_companion_short_covers.py` (`--only oclock` etc. for one cover). Needs the three source clips at `research/<id>/video.mp4`.
- Both W51 scripts share palette, Archivo, lockup, sticker, footer and frame helpers in `tools/blue_ink_graphics.py` (Pillow + imageio_ffmpeg; set `FFMPEG` to override the ffmpeg binary).
- Fonts: the W51 scripts use the bundled Archivo TTFs in `design/spotlights/ara-africa/assets/fonts/` and accept `MAINSTAY_FONT` as an override. Older generators default to the variable font at `/tmp/fonts/Archivo.ttf` or `MAINSTAY_FONT`.
- Edit the scripts' CONFIG/palette to rebrand.