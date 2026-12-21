from PIL import Image, ImageDraw, ImageFont
import os

out = r'C:\Users\otsil\Documents\GitHub\MAINSTAY-TV\Content-data\ara-africa\single-song-cards'
os.makedirs(out, exist_ok=True)

designs = [
    {
        'title': 'The Strangest Shot in SA Music',
        'artist': 'ARA AFRICA',
        'theme_color': (210, 85, 22),
        'accent_color': (0, 180, 0),
        'theme': 'desert',
    },
    {
        'title': 'The Video That Changes Mood With the Light',
        'artist': 'ARA AFRICA',
        'theme_color': (218, 165, 32),
        'accent_color': (25, 25, 112),
        'theme': 'light',
    },
    {
        'title': 'This Intro Does Not Say Hello',
        'artist': 'ARA AFRICA',
        'theme_color': (50, 50, 50),
        'accent_color': (255, 255, 255),
        'theme': 'bw',
    },
    {
        'title': '3 Songs, 3 Moods: ARA AFRICA',
        'artist': 'ARA AFRICA',
        'theme_color': (25, 25, 112),
        'accent_color': (218, 165, 32),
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
    font_large = ImageFont.truetype(fn, 100)
    font_medium = ImageFont.truetype(fn, 72)
    font_small = ImageFont.truetype(fn, 48)
except:
    font_large = ImageFont.load_default()
    font_medium = ImageFont.load_default()
    font_small = ImageFont.load_default()

for d in designs:
    for size_key, (w, h) in sizes.items():
        im = Image.new('RGB', (w, h), d['theme_color'])
        draw = ImageDraw.Draw(im)
        
        # Gradient from top to bottom
        for y in range(h):
            ratio = y / h
            r = int(d['theme_color'][0] * (1 - ratio * 0.3))
            g = int(d['theme_color'][1] * (1 - ratio * 0.3))
            b = int(d['theme_color'][2] * (1 - ratio * 0.3))
            draw.line([(0, y), (w, y)], fill=(r, g, b))
        
        # Accent stripe at bottom
        stripe_h = 100
        draw.rectangle([0, h - stripe_h, w, h], fill=(*d['accent_color'], 200))
        
        # Title centered top
        title_font = font_large
        bbox = draw.textbbox((0, 0), d['title'], font=title_font)
        title_w = bbox[2] - bbox[0]
        title_h = bbox[3] - bbox[1]
        title_x = (w - title_w) / 2
        title_y = 120
        draw.text((title_x, title_y), d['title'], fill=(255, 255, 255), font=title_font)
        
        # Divider line
        line_y = title_y + title_h + 20
        draw.line([(w*0.1, line_y), (w*0.9, line_y)], fill=d['accent_color'], width=4)
        
        # Artist name
        artist_font = font_medium
        bbox2 = draw.textbbox((0, 0), d['artist'], font=artist_font)
        artist_w = bbox2[2] - bbox2[0]
        artist_h = bbox2[3] - bbox2[1]
        artist_x = (w - artist_w) / 2
        artist_y = line_y + 60
        draw.text((artist_x, artist_y), d['artist'], fill=d['accent_color'], font=artist_font)
        
        # Theme label
        theme_text = d['theme']
        small_font = font_small
        bbox3 = draw.textbbox((0, 0), theme_text, font=small_font)
        tw = bbox3[2] - bbox3[0]
        th = bbox3[3] - bbox3[1]
        draw.text((w - tw - 20, h - th - 20), theme_text, fill=(200, 200, 200), font=small_font)
        
        safe_title = d['title'][:30].replace(' ', '_')
        outpath = os.path.join(out, f'{safe_title}-{size_key}.png')
        im.save(outpath, quality=93)
        print(f'Saved: {outpath} ({w}x{h})')

print('\nAll title cards created.')