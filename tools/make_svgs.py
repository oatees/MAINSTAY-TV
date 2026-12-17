"""Generate Graphite-ready SVG versions of the MainStay brand graphics.

Uses the blue-on-ink identity: ink #0B1220, accent blue #3B8CFF, Archivo.
Outputs into brand/graphics/:
  logo-wordmark.svg, logo-monogram.svg, profile-ig.svg,
  ig-feed-post.svg, ig-story.svg, wa-broadcast-header.svg, highlight-*.svg
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand" / "graphics"
OUT.mkdir(parents=True, exist_ok=True)

INK = "#0B1220"
BLUE = "#3B8CFF"
SOFT = "#9CC4FF"
TEXT = "#F6F8FC"
BODY = "#C7D3E6"
MUTED = "#8395B0"
RULE = "#22314A"

DISPLAY = "Archivo, Arial Black, Arial, sans-serif"
TEXTFONT = "Archivo, Arial, sans-serif"


def svg(W, H, body, start=0.45):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <linearGradient id="wash" x1="{start}" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{BLUE}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{BLUE}" stop-opacity="0.133"/>
    </linearGradient>
  </defs>
  <rect width="{W}" height="{H}" fill="{INK}"/>
  <rect width="{W}" height="{H}" fill="url(#wash)"/>
{body}
</svg>
'''


def save(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"saved {name}")


def sticker_w(text, size=22):
    return round(len(text) * size * 0.64 + 44)


def sticker(x, y, text, size=22, angle=-4):
    w = sticker_w(text, size)
    h = round(size * 1.25 + 24)
    return f'''  <g transform="translate({x} {y}) rotate({angle})">
    <rect width="{w}" height="{h}" fill="{BLUE}"/>
    <text x="{w/2}" y="{h/2 + size * 0.35}" text-anchor="middle" font-family="{TEXTFONT}" font-size="{size}" font-weight="800" letter-spacing="2.2" fill="{INK}">{text}</text>
  </g>'''


def lockup(x, y, size=22, square=13, text="MAINSTAY TV"):
    return f'''  <rect x="{x}" y="{y + round(size * 0.32)}" width="{square}" height="{square}" fill="{BLUE}"/>
  <text x="{x + square + 14}" y="{y + size * 0.92}" font-family="{TEXTFONT}" font-size="{size}" font-weight="700" letter-spacing="{size * 0.16:.1f}" fill="{SOFT}">{text}</text>'''


def footer(x, y, handle, size=26):
    sq = max(8, size // 3)
    return f'''  <rect x="{x}" y="{y}" width="{sq}" height="{sq}" fill="{BLUE}"/>
  <text x="{x + sq + 14}" y="{y + size * 0.92}" font-family="{TEXTFONT}" font-size="{size}" font-weight="500" fill="{MUTED}">{handle}</text>'''


def logo_wordmark():
    W, H = 1200, 400
    body = f'''  <text x="600" y="204" text-anchor="middle" font-family="{DISPLAY}" font-size="150" font-weight="900" fill="{TEXT}">MAINSTAY<tspan fill="{BLUE}" dx="18">TV</tspan></text>
  <rect x="480" y="234" width="240" height="8" fill="{BLUE}"/>
  <rect x="502" y="292" width="10" height="10" fill="{BLUE}"/>
  <text x="526" y="302" font-family="{TEXTFONT}" font-size="30" font-weight="500" fill="{MUTED}">@mainstaytv</text>'''
    save("logo-wordmark.svg", svg(W, H, body, start=0.42))


def monogram_svg():
    W, H = 1080, 1080
    body = f'''  <text x="540" y="652" text-anchor="middle" font-family="{DISPLAY}" font-size="500" font-weight="900" fill="{TEXT}">M<tspan fill="{BLUE}" dx="10">S</tspan></text>
  <rect x="421" y="704" width="238" height="14" fill="{BLUE}"/>
  <text x="540" y="782" text-anchor="middle" font-family="{TEXTFONT}" font-size="36" font-weight="700" letter-spacing="5.4" fill="{SOFT}">MAINSTAY TV</text>'''
    content = svg(W, H, body, start=0.22)
    save("logo-monogram.svg", content)
    save("profile-ig.svg", content)


def feed_post_svg():
    W, H = 1080, 1080
    sw = sticker_w("CULTURE DROP", 22)
    body = "\n".join([
        f'  <rect x="0" y="0" width="14" height="{H}" fill="{BLUE}"/>',
        lockup(72, 70, 22, 14),
        sticker(W - 72 - sw, 62, "CULTURE DROP", 22),
        f'  <text x="{W - 54}" y="966" text-anchor="end" font-family="{DISPLAY}" font-size="330" font-weight="900" fill="{RULE}">TV</text>',
        f'  <text x="70" y="350" font-family="{DISPLAY}" font-size="252" font-weight="900" fill="{TEXT}">NEW</text>',
        f'  <text x="70" y="542" font-family="{DISPLAY}" font-size="252" font-weight="900" fill="{BLUE}">DROP</text>',
        f'  <rect x="72" y="577" width="172" height="9" fill="{BLUE}"/>',
        f'  <text x="72" y="650" font-family="{TEXTFONT}" font-size="38" font-weight="500" fill="{BODY}">Fresh from the culture desk. Tap in.</text>',
        footer(72, 992, "@mainstaytv", 27),
    ])
    save("ig-feed-post.svg", svg(W, H, body, start=0.24))


def story_svg():
    W, H = 1080, 1920
    sw = sticker_w("NEW DROP", 24)
    ticker_text = "NEW TOP 3 EVERY WEEK  ·  HERE TO STAY"
    body = "\n".join([
        f'  <rect x="0" y="0" width="16" height="{H}" fill="{BLUE}"/>',
        lockup(76, 222, 26, 16),
        sticker(W - 76 - sw, 206, "NEW DROP", 24),
        f'  <text x="{W - 58}" y="1320" text-anchor="end" font-family="{DISPLAY}" font-size="430" font-weight="900" fill="{RULE}">TV</text>',
        f'  <text x="70" y="556" font-family="{DISPLAY}" font-size="300" font-weight="900" fill="{TEXT}">STAY</text>',
        f'  <text x="70" y="788" font-family="{DISPLAY}" font-size="300" font-weight="900" fill="{BLUE}">TUNED</text>',
        f'  <rect x="76" y="830" width="184" height="10" fill="{BLUE}"/>',
        f'  <text x="76" y="904" font-family="{TEXTFONT}" font-size="42" font-weight="500" fill="{BODY}">New culture drop — tap to watch.</text>',
        f'  <text x="76" y="1340" font-family="{TEXTFONT}" font-size="22" font-weight="700" letter-spacing="3.4" fill="{MUTED}">CULTURE, CURATED.</text>',
        f'  <rect x="0" y="1432" width="{W}" height="92" fill="{BLUE}"/>',
        f'  <text x="540" y="1485" text-anchor="middle" font-family="{DISPLAY}" font-size="38" font-weight="900" letter-spacing="2.0" fill="{INK}">{ticker_text}</text>',
        footer(76, 1580, "@mainstaytv", 28),
    ])
    save("ig-story.svg", svg(W, H, body, start=0.24))


def broadcast_header_svg():
    W, H = 1910, 1000
    sw = sticker_w("HERE TO STAY", 28)
    body = "\n".join([
        f'  <rect x="0" y="0" width="18" height="{H}" fill="{BLUE}"/>',
        lockup(104, 98, 28, 18, text="MAINSTAY TV  ·  WHATSAPP CHANNEL"),
        sticker(W - 104 - sw, 92, "HERE TO STAY", 28),
        f'  <text x="{W - 100}" y="880" text-anchor="end" font-family="{DISPLAY}" font-size="330" font-weight="900" fill="{RULE}">TV</text>',
        f'  <text x="100" y="310" font-family="{DISPLAY}" font-size="176" font-weight="900" fill="{TEXT}">STAY</text>',
        f'  <text x="100" y="446" font-family="{DISPLAY}" font-size="176" font-weight="900" fill="{BLUE}">CONNECTED</text>',
        f'  <rect x="104" y="480" width="212" height="10" fill="{BLUE}"/>',
        f'  <text x="104" y="560" font-family="{TEXTFONT}" font-size="42" font-weight="500" fill="{BODY}">Drops, Top 3 and culture — straight to your phone.</text>',
        footer(104, 890, "@mainstaytv", 32),
    ])
    save("wa-broadcast-header.svg", svg(W, H, body, start=0.4))


def highlight_svgs():
    W, H = 1080, 1080
    for label in ("Top 3", "Artists", "Drops", "Culture"):
        slug = label.lower().replace(" ", "-")
        if label == "Top 3":
            text = f'  <text x="540" y="582" text-anchor="middle" font-family="{DISPLAY}" font-size="260" font-weight="900" fill="{TEXT}">TOP<tspan fill="{BLUE}" dx="22">3</tspan></text>'
            rule_y, label_y = 624, 686
        else:
            sizes = {"Artists": 164, "Drops": 200, "Culture": 160}
            size = sizes.get(label, 170)
            text = f'  <text x="540" y="552" text-anchor="middle" font-family="{DISPLAY}" font-size="{size}" font-weight="900" fill="{TEXT}">{label.upper()}</text>'
            rule_y, label_y = 594, 656
        body = "\n".join([
            text,
            f'  <rect x="472" y="{rule_y}" width="136" height="9" fill="{BLUE}"/>',
            f'  <text x="540" y="{label_y}" text-anchor="middle" font-family="{TEXTFONT}" font-size="28" font-weight="700" letter-spacing="4.4" fill="{SOFT}">MAINSTAY TV</text>',
        ])
        save(f"highlight-{slug}.svg", svg(W, H, body, start=0.26))


if __name__ == "__main__":
    logo_wordmark()
    monogram_svg()
    feed_post_svg()
    story_svg()
    broadcast_header_svg()
    highlight_svgs()
    print("done")
