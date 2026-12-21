from PIL import Image, ImageDraw, ImageFont
import os

out = r'C:\Users\otsil\Documents\GitHub\MAINSTAY-TV\Content-data\ara-africa\social-thumbnails'
os.makedirs(out, exist_ok=True)

# Thumbnail designs based on each song's key visual from scripts:
# Kalahari: TV in field, desert, CRT screen
# Mosetsana: golden hour vs blue hour, road, temperature change
# Badimo Ba Mpitsa: walk in B/W, bucket hat, shades, dirt path
# 3 Songs 3 Moods: combined three tracks

thumbs = [
    {
        'title': 'Kalahari Freestyle',
        'theme_color': (210, 85, 22),    # warm desert orange
        'accent_color': (0, 180, 0),      # CRT green
        'overlay_text': 'TV in the Desert',
        'theme': 'desert',
    },
    {
        'title': 'Mosetsana',
        'theme_color': (218, 165, 32),    # goldenrod gold
        'accent_color': (25, 25, 112),    # midnight blue
        'overlay_text': 'Gold to Blue',
        'theme': 'light',
    },
    {
        'title': 'Badimo Ba Mpitsa',
        'theme_color': (30, 30, 30),      # dark path
        'accent_color': (220, 220, 220),  # white highlights
        'overlay_text': 'B/W Walk',
        'theme': 'bw',
    },
    {
        'title': '3 Songs 3 Moods',
        'theme_color': (25, 25, 112),     # deep blue
        'accent_color': (218, 165, 32),   # gold
        'overlay_text': '3 Moods',
        'theme': 'combined',
    },
]

sizes = {
    'tiktok': (1080, 1920),
    'youtube': (1280, 720),
    'square': (1080, 1080),
}

try:
    fn = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    font_large = ImageFont.truetype(fn, 80)
    font_medium = ImageFont.truetype(fn, 56)
    font_small = ImageFont.truetype(fn, 40)
except:
    font_large = ImageFont.load_default()
    font_medium = ImageFont.load_default()
    font_small = ImageFont.load_default()

for t in thumbs:
    for size_key, (w, h) in sizes.items():
        im = Image.new('RGB', (w, h), t['theme_color'])
        draw = ImageDraw.Draw(im)
        
        # Add a darker bottom stripe for text (like YouTube thumbnail safe area)
        stripe_h = int(h * 0.25)
        draw.rectangle([0, h - stripe_h, w, h], fill=(*t['theme_color'], 255))
        
        # Gradient from top to the stripe boundary
        stripe_y = h - stripe_h
        for y in range(stripe_y):
            ratio = y / stripe_y
            r = int(t['theme_color'][0] * (1 - ratio * 0.3))
            g = int(t['theme_color'][1] * (1 - ratio * 0.3))
            b = int(t['theme_color'][2] * (1 - ratio * 0.3))
            draw.line([(0, y), (w, y)], fill=(r, g, b))
        
        # Overlay text
        txt = t['overlay_text']
        # Split text if too long for the space
        bbox = draw.textbbox((0, 0), txt, font=font_large)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        
        # Try to fit; if not, adjust
        x = (w - text_w) / 2
        y = h - stripe_h + (stripe_h - text_h) / 2
        
        draw.text((x, y), txt, fill=(255, 255, 255), font=font_large)
        
        # Small accent line at top
        line_h = 6
        draw.rectangle([0, 0, w, line_h], fill=t['accent_color'])
        
        # Theme label bottom-left
        theme_text = t['theme']
        bbox2 = draw.textbbox((0, 0), theme_text, font=font_small)
        tw2 = bbox2[2] - bbox2[0]
        th2 = bbox2[3] - bbox2[1]
        draw.text((15, h - th2 - 15), theme_text, fill=(200, 200, 200), font=font_small)
        
        # YouTube-style play button icon in corner
        # Simple red rectangle with white triangle
        px, py = w - 40, 15
        draw.rectangle([px, py, px + 30, py + 30], fill=(231, 76, 60))  # YouTube red
        # White play triangle
        draw.polygon([(px + 15, py + 5), (px + 5, py + 25), (px + 25, py + 25)], fill=(255, 255, 255))
        
        safe_title = t['title'][:25].replace(' ', '_')
        outpath = os.path.join(out, f'{safe_title}-{size_key}.png')
        im.save(outpath, quality=93)
        print(f'Saved: {outpath} ({w}x{h})')

print('\nAll social thumbnails created.')