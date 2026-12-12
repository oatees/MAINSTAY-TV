from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV")
OUT = ROOT / "brand" / "graphics"
OUT.mkdir(parents=True, exist_ok=True)
FONT = Path(r"C:\Windows\Fonts")

NAVY = (11, 31, 58)
BLUE = (37, 99, 235)
WHITE = (255, 255, 255)
SLATE = (203, 213, 225)
MUTED = (143, 168, 196)

TRACKS = [
    ("01", "Jollof", "G-TECH 2bit, Priddy Ugly, Giftinperson & Roiii", "tBSL3i7DSmI"),
    ("02", "4Sho", "Flow Jones Jr. ft. Yung Tyran", "kOcDw_soA4w"),
    ("03", "GIMBA", "Hurricane Dan Fischer", "Lmv6iRh-LUc"),
]


def f(name, size):
    return ImageFont.truetype(str(FONT / name), size)


def cover(image, box):
    iw, ih = image.size
    bw, bh = box
    scale = max(bw / iw, bh / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    resized = image.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - bw) // 2
    top = (nh - bh) // 2
    return resized.crop((left, top, left + bw, top + bh))


def logo(draw, x, y, scale=1.0):
    tracked = f("segoeuib.ttf", int(20 * scale))
    draw.text((x, y), "MAINSTAY", font=tracked, fill=WHITE)
    tx = draw.textlength("MAINSTAY", font=tracked)
    draw.rectangle((x + tx + int(14 * scale), y + int(8 * scale), x + tx + int(14 * scale) + int(48 * scale), y + int(12 * scale)), fill=BLUE)


def wrap(draw, text, font, max_width):
    words = text.split()
    lines, line = [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if draw.textlength(candidate, font=font) <= max_width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def add_photo(base, image, box, inset=0, dark=0.18):
    photo = cover(image, box)
    photo = photo.convert("RGBA")
    if dark:
        shade = Image.new("RGBA", photo.size, (11, 31, 58, int(255 * dark)))
        photo = Image.alpha_composite(photo, shade)
    base.paste(photo, box[:2], photo)


def make_instagram():
    w, h = 1080, 1350
    img = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(img)

    hero = Image.open(ROOT / "research" / "thumbnails" / "tBSL3i7DSmI.jpg").convert("RGB")
    hero = cover(hero, (1080, 760))
    hero = hero.filter(ImageFilter.GaussianBlur(0.2)).convert("RGBA")
    hero = Image.alpha_composite(hero, Image.new("RGBA", (1080, 760), (11, 31, 58, 72)))
    img.paste(hero.convert("RGB"), (0, 0))

    d = ImageDraw.Draw(img)
    d.rectangle((0, 610, w, 760), fill=NAVY)
    d.rectangle((64, 86, 64 + 54, 94), fill=BLUE)
    logo(d, 64, 112, 1.0)

    d.text((64, 154), "01", font=f("ariblk.ttf", 210), fill=BLUE)
    title = f("ariblk.ttf", 124)
    d.text((64, 430), "JOLLOF", font=title, fill=WHITE)

    d.rectangle((64, 790, 1016, 792), fill=(203, 213, 225, 110))
    d.text((64, 835), "THIS WEEK'S", font=f("segoeuib.ttf", 28), fill=SLATE)
    d.text((64, 872), "TOP 3", font=f("ariblk.ttf", 82), fill=WHITE)

    y = 1000
    for num, title_text, artist, vid in TRACKS:
        d.text((64, y), num, font=f("segoeuib.ttf", 26), fill=BLUE)
        d.text((140, y - 8), title_text, font=f("ariblk.ttf", 46), fill=WHITE)
        artist_font = f("segoeui.ttf", 22)
        d.text((140, y + 48), artist, font=artist_font, fill=SLATE)
        y += 110

    d.rectangle((64, 1268, 210, 1274), fill=BLUE)
    d.text((64, 1288), "@mainstay", font=f("segoeui.ttf", 22), fill=MUTED)
    img.save(OUT / "ig-top3-2026-W50.png", optimize=True)


def make_tiktok():
    w, h = 1080, 1920
    img = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(img)

    # Real video thumbnail strip; no stock imagery.
    source = [
        (ROOT / "research" / "thumbnails" / "tBSL3i7DSmI.jpg", "JOLLOF", "01"),
        (ROOT / "research" / "thumbnails" / "kOcDw_soA4w.jpg", "4SHO", "02"),
        (ROOT / "research" / "thumbnails" / "Lmv6iRh-LUc.jpg", "GIMBA", "03"),
    ]
    strip_h = 830
    for i, (path, title_text, num) in enumerate(source):
        box_y = i * 770
        photo = cover(Image.open(path).convert("RGB"), (1080, 770))
        img.paste(photo, (0, box_y))

    shade = Image.new("RGBA", (w, h), (11, 31, 58, 110))
    img = Image.alpha_composite(img.convert("RGBA"), shade).convert("RGB")
    d = ImageDraw.Draw(img)

    d.rectangle((0, 0, w, 260), fill=(11, 31, 58, 238))
    d.rectangle((64, 84, 118, 92), fill=BLUE)
    logo(d, 64, 112, 1.0)
    d.text((64, 270), "WEEK 50", font=f("segoeuib.ttf", 32), fill=SLATE)
    d.text((64, 318), "TOP 3", font=f("ariblk.ttf", 130), fill=WHITE)

    y = 1390
    d.rectangle((64, y - 30, 1016, y - 26), fill=(203, 213, 225, 120))
    for num, title_text, artist, vid in TRACKS:
        d.text((64, y), num, font=f("segoeuib.ttf", 28), fill=BLUE)
        d.text((150, y - 10), title_text, font=f("ariblk.ttf", 52), fill=WHITE)
        d.text((150, y + 52), artist, font=f("segoeui.ttf", 22), fill=SLATE)
        y += 120

    d.rectangle((64, 1794, 210, 1800), fill=BLUE)
    d.text((64, 1820), "@mainstaytv267", font=f("segoeui.ttf", 24), fill=MUTED)
    img.save(OUT / "tiktok-top3-2026-W50.png", optimize=True)


def make_whatsapp():
    w, h = 1080, 1080
    img = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(img)

    photo = cover(Image.open(ROOT / "research" / "thumbnails" / "tBSL3i7DSmI.jpg").convert("RGB"), (1080, 650))
    img.paste(photo, (0, 0))

    d = ImageDraw.Draw(img)
    d.rectangle((64, 84, 118, 92), fill=BLUE)
    logo(d, 64, 112, 1.0)
    d.text((64, 180), "WEEK 50", font=f("segoeuib.ttf", 34), fill=SLATE)

    d.rectangle((0, 650, w, h), fill=NAVY)
    d.text((64, 690), "TOP 3", font=f("ariblk.ttf", 104), fill=WHITE)

    y = 830
    for num, title_text, artist, vid in TRACKS:
        d.text((64, y), num, font=f("segoeuib.ttf", 24), fill=BLUE)
        d.text((132, y - 6), title_text, font=f("ariblk.ttf", 38), fill=WHITE)
        d.text((132, y + 42), artist, font=f("segoeui.ttf", 19), fill=SLATE)
        y += 78

    d.rectangle((64, 1032, 210, 1038), fill=BLUE)
    d.text((64, 1050), "@mainstay", font=f("segoeui.ttf", 20), fill=MUTED)
    img.save(OUT / "whatsapp-top3-2026-W50.png", optimize=True)


make_instagram()
make_tiktok()
make_whatsapp()
print("saved:")
print(OUT / "ig-top3-2026-W50.png")
print(OUT / "tiktok-top3-2026-W50.png")
print(OUT / "whatsapp-top3-2026-W50.png")
