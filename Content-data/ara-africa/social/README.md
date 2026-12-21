# ARA AFRICA — Social Kit

Blue-on-Ink system (ink `#0B1220`, accent blue `#3B8CFF`, Archivo). Photography is
taken from the cleared ARA AFRICA sources in `Content-data/ara-africa/research/`
(rights confirmed by ARA AFRICA in `ARA-SPOTLIGHT-001/package.json`).

| File | Size | Use |
|------|------|-----|
| yt-thumbnail-1280x720.png | 1280x720 | YouTube thumbnail |
| shorts-cover-1080x1920.png | 1080x1920 | YouTube Shorts cover |
| tiktok-cover-1080x1920.png | 1080x1920 | TikTok cover |
| ig-feed-1080x1080.png | 1080x1080 | Instagram feed (square) |
| ig-feed-1080x1350.png | 1080x1350 | Instagram feed (portrait) |
| ig-story-1080x1920.png | 1080x1920 | Instagram Story / Reel cover |
| wa-status-1080x1920.png | 1080x1920 | WhatsApp Status |
| wa-channel-header-1910x1000.png | 1910x1000 | WhatsApp Channel header |

Handles: `@mainstaytv` on YouTube, Instagram and WhatsApp; `@mainstaytv267` on TikTok.

## Palettes

The same eight surfaces render in three accent families (the one-accent rule is kept):

| Folder | Accent | Feel |
|--------|--------|------|
| (root) | Blue `#3B8CFF` | MainStay Blue-on-Ink, the default |
| `gold/` | Amber `#E0A526` | Warm, matches the ARA golden-hour material |
| `mono/` | Paper white | Editorial monochrome |

Regenerate everything: `python make_ara_social.py` (frames are cached in `_frames/`).
