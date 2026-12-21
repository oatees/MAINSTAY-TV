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

PNGs are ready to upload. SVGs are editable in Graphite (File → Import). The SVG files use Archivo where available and fall back to Arial Black / Arial.

## Editing in Graphite

1. Open https://editor.graphite.art/
2. File → Import → select any `.svg` from this folder
3. Adjust text, colors, layout; Export (File → Export) to PNG at the target size

## Regenerating

- PNGs: `python3 tools/make_graphics.py`
- YouTube avatar, banner and watermark: `python3 tools/make_youtube_art.py`
- SVGs: `python3 tools/make_svgs.py`
- Weekly Top 3 cards for YouTube, Instagram, TikTok and WhatsApp: `python3 tools/make_top3_social_graphics.py` (edit `tools/top3_config.py` first)
- Font: the bundled Archivo in `design/spotlights/ara-africa/assets/fonts`, or set `MAINSTAY_FONT` to a variable Archivo TTF.
- Edit the scripts' CONFIG/palette to rebrand.