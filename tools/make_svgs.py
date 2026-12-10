"""Generate Graphite-ready SVG versions of the MainStay brand graphics."""
from __future__ import annotations
from pathlib import Path

ROOT = Path(r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV")
OUT = ROOT / "brand" / "graphics"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#0B1F3A"; NAVY_CARD = "#102A4C"; CARD_BORDER = "#23405F"
BLUE = "#2563EB"; BLUE_SOFT = "#6FA8FF"; WHITE = "#FFFFFF"
BODY = "#C9D6E5"; MUTED = "#8FA8C4"

def svg(W, H, body):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="wash" x1="0.55" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0B1F3A" stop-opacity="0"/>
      <stop offset="100%" stop-color="#2563EB" stop-opacity="0.18"/>
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" fill="{NAVY}"/>
  <rect width="{W}" height="{H}" fill="url(#wash)"/>
{body}
</svg>'''

def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"saved {OUT / name}")


# logo-wordmark
W, H = 1200, 400
body = f'''
  <text x="{W/2}" y="200" font-family="Arial Black, Arial, sans-serif" font-size="150" font-weight="900" fill="{WHITE}" text-anchor="middle">MAINSTAY</text>
  <rect x="{(W-260)/2}" y="240" width="260" height="6" fill="{BLUE}"/>
  <text x="{W/2}" y="300" font-family="Segoe UI, Arial, sans-serif" font-size="34" fill="{MUTED}" text-anchor="middle">@mainstay</text>
'''
save("logo-wordmark.svg", svg(W, H, body))

# monogram
W, H = 1080, 1080
body = f'''
  <rect x="120" y="120" width="840" height="840" rx="60" fill="{NAVY_CARD}" stroke="{CARD_BORDER}" stroke-width="4"/>
  <rect x="120" y="180" width="8" height="720" fill="{BLUE}"/>
  <text x="540" y="620" font-family="Arial Black, Arial, sans-serif" font-size="360" font-weight="900" fill="{WHITE}" text-anchor="middle">MS</text>
  <text x="540" y="940" font-family="Segoe UI, Arial, sans-serif" font-size="40" fill="{MUTED}" text-anchor="middle">@mainstay</text>
'''
save("logo-monogram.svg", svg(W, H, body))

# profile (use ig as representative)
W, H = 1080, 1080
body = f'''
  <text x="540" y="560" font-family="Arial Black, Arial, sans-serif" font-size="300" font-weight="900" fill="{WHITE}" text-anchor="middle">MS</text>
  <rect x="450" y="700" width="180" height="5" fill="{BLUE}"/>
  <text x="540" y="760" font-family="Segoe UI, Arial, sans-serif" font-size="36" fill="{BLUE_SOFT}" text-anchor="middle">MAINSTAY</text>
'''
save("profile-ig.svg", svg(W, H, body))

# feed post
W, H = 1080, 1080
body = f'''
  <text x="96" y="140" font-family="Segoe UI, Arial, sans-serif" font-size="26" font-weight="700" fill="{BLUE_SOFT}" letter-spacing="3">MAINSTAY  ·  CULTURE DROP</text>
  <text x="96" y="270" font-family="Arial Black, Arial, sans-serif" font-size="96" font-weight="900" fill="{WHITE}">NEW</text>
  <text x="96" y="370" font-family="Arial Black, Arial, sans-serif" font-size="96" font-weight="900" fill="{BLUE}">DROP</text>
  <rect x="96" y="400" width="140" height="6" fill="{BLUE}"/>
  <text x="96" y="460" font-family="Segoe UI, Arial, sans-serif" font-size="34" fill="{BODY}">Fresh from the culture desk. Tap in.</text>
  <text x="96" y="1000" font-family="Segoe UI, Arial, sans-serif" font-size="28" fill="{MUTED}">@mainstay</text>
'''
save("ig-feed-post.svg", svg(W, H, body))

# story template (ig)
W, H = 1080, 1920
body = f'''
  <text x="80" y="290" font-family="Segoe UI, Arial, sans-serif" font-size="28" font-weight="700" fill="{BLUE_SOFT}" letter-spacing="3">MAINSTAY  ·  INSTAGRAM</text>
  <text x="80" y="400" font-family="Arial Black, Arial, sans-serif" font-size="110" font-weight="900" fill="{WHITE}">STAY</text>
  <text x="80" y="520" font-family="Arial Black, Arial, sans-serif" font-size="110" font-weight="900" fill="{BLUE}">TUNED</text>
  <rect x="80" y="560" width="160" height="6" fill="{BLUE}"/>
  <text x="80" y="620" font-family="Segoe UI, Arial, sans-serif" font-size="40" fill="{BODY}">New culture drop — swipe up to watch.</text>
  <text x="{W/2}" y="{H-100}" font-family="Segoe UI, Arial, sans-serif" font-size="32" fill="{MUTED}" text-anchor="middle">@mainstay</text>
'''
save("ig-story.svg", svg(W, H, body))

# broadcast header
W, H = 1910, 1000
body = f'''
  <text x="120" y="170" font-family="Segoe UI, Arial, sans-serif" font-size="30" font-weight="700" fill="{BLUE_SOFT}" letter-spacing="3">MAINSTAY  ·  WHATSAPP CHANNEL</text>
  <text x="120" y="370" font-family="Arial Black, Arial, sans-serif" font-size="150" font-weight="900" fill="{WHITE}">STAY</text>
  <text x="120" y="530" font-family="Arial Black, Arial, sans-serif" font-size="150" font-weight="900" fill="{BLUE}">CONNECTED</text>
  <rect x="120" y="570" width="200" height="6" fill="{BLUE}"/>
  <text x="120" y="640" font-family="Segoe UI, Arial, sans-serif" font-size="44" fill="{BODY}">Drops, Top 3 and culture — straight to your phone.</text>
  <text x="120" y="{H-80}" font-family="Segoe UI, Arial, sans-serif" font-size="36" fill="{MUTED}">@mainstay</text>
'''
save("wa-broadcast-header.svg", svg(W, H, body))

# highlight covers
for label in ("Top 3", "Artists", "Drops", "Culture"):
    W, H = 1080, 1080
    slug = label.lower().replace(" ", "-")
    lines = label.split()
    if len(lines) == 1:
        t1, t2 = label, ""
    else:
        t1, t2 = lines[0], " ".join(lines[1:])
    text_svg = f'<text x="540" y="500" font-family="Arial Black, Arial, sans-serif" font-size="96" font-weight="900" fill="{WHITE}" text-anchor="middle">{t1}</text>'
    if t2:
        text_svg += f'\n  <text x="540" y="610" font-family="Arial Black, Arial, sans-serif" font-size="96" font-weight="900" fill="{WHITE}" text-anchor="middle">{t2}</text>'
    body = f'''
  {text_svg}
  <rect x="480" y="640" width="120" height="5" fill="{BLUE}"/>
  <text x="540" y="700" font-family="Segoe UI, Arial, sans-serif" font-size="34" fill="{BLUE_SOFT}" text-anchor="middle">MAINSTAY</text>
'''
    save(f"highlight-{slug}.svg", svg(W, H, body))

print("done")
