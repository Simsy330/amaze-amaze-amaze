"""Make smaller WebP copies of the project screenshots for faster pages.

For each assets/projects/<name>.png, writes WebP copies 480, 960 and 1280
pixels wide (<name>-480.webp and so on). Project cards and pages then let the browser pick the smallest
one that looks sharp, falling back to the PNG in browsers without WebP.

Run:  python scripts/make_thumbnails.py   (needs: pip install pillow)
screenshot_dashboards.py runs this automatically after taking screenshots.
"""

import sys

from PIL import Image

from dashboards import ROOT

FOLDER = ROOT / "assets" / "projects"
WIDTHS = (480, 960, 1280)
QUALITY = 82


def make_thumbnails() -> int:
    made = 0
    for png in sorted(FOLDER.glob("*.png")):
        with Image.open(png) as image:
            image = image.convert("RGB")
            for width in WIDTHS:
                height = round(image.height * width / image.width)
                target = FOLDER / f"{png.stem}-{width}.webp"
                image.resize((width, height), Image.LANCZOS).save(target, "WEBP", quality=QUALITY, method=6)
                print(f"saved {target.relative_to(ROOT)} ({target.stat().st_size // 1024} KB)")
                made += 1
    return made


if __name__ == "__main__":
    make_thumbnails()
    sys.exit(0)
