"""Read-only readiness check of the ARA AFRICA graphics folders."""
import os
from PIL import Image

ROOT = os.path.join(r"C:\Users\otsil\Documents\GitHub\MAINSTAY-TV", "Content-data", "ara-africa")
EXPECT = {
    "single-song-cards": {"-square": (1080, 1080), "-tiktok": (1080, 1920), "-youtube": (1280, 720)},
    "social-thumbnails": {"-square": (1080, 1080), "-tiktok": (1080, 1920), "-youtube": (1280, 720)},
}
issues = []


def check(folder, name):
    p = os.path.join(ROOT, folder, name)
    try:
        im = Image.open(p)
        im.verify()
        im = Image.open(p)
    except Exception as exc:  # noqa: BLE001
        issues.append((folder, name, f"unreadable: {exc}"))
        return None
    return im


for folder in ("single-song-cards", "social-thumbnails"):
    rules = EXPECT[folder]
    for name in sorted(os.listdir(os.path.join(ROOT, folder))):
        p = os.path.join(ROOT, folder, name)
        if os.path.isdir(p):
            print(f"{folder:18s} {name:45s} dir ({len(os.listdir(p))} entries)")
            continue
        if not name.lower().endswith(".png"):
            print(f"{folder:18s} {name:45s} non-png")
            continue
        im = check(folder, name)
        if im is None:
            continue
        exp = next((sz for suf, sz in rules.items() if name.endswith(suf + ".png")), None)
        ok = exp is None or im.size == exp
        if not ok:
            issues.append((folder, name, f"size {im.size} != {exp}"))
        print(f"{folder:18s} {name:45s} {im.format} {str(im.size):12s} {'ok' if ok else 'SIZE MISMATCH'}")

folder = "social"
for name in sorted(os.listdir(os.path.join(ROOT, folder))):
    p = os.path.join(ROOT, folder, name)
    if os.path.isdir(p):
        print(f"{folder:18s} {name:45s} dir ({len(os.listdir(p))} entries)")
        continue
    if not name.lower().endswith(".png"):
        print(f"{folder:18s} {name:45s} non-png")
        continue
    im = check(folder, name)
    if im is not None:
        print(f"{folder:18s} {name:45s} {im.format} {str(im.size):12s} ok")

print()
print("ISSUES:", issues if issues else "none")
