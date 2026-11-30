"""Make a link-preview ("share") image for every page of the built site.

Reads each page in _site/ (build first with `bundle exec jekyll build`), takes its
title and description, and draws a 1200x630 card in the site's style to
assets/share/<page>.png. The layout uses the image automatically in the page's
link-preview tags; pages without one fall back to the profile photo.

Run:  python scripts/make_share_images.py [--channel chrome]
Then rebuild the site so the new images are included.
"""

import argparse
import html
import sys
from html.parser import HTMLParser
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
OUTPUT = ROOT / "assets" / "share"
SITE_NAME = "Matthew Sims"
SITE_ADDRESS = "simsy330.github.io/amaze-amaze-amaze"
SKIP = {"404.html"}


class HeadReader(HTMLParser):
    """Collect the <title>, meta description and robots tag from a page."""

    def __init__(self):
        super().__init__()
        self.title = ""
        self.description = ""
        self.noindex = False
        self._in_title = False
        self._title_done = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title" and not self._title_done:
            self._in_title = True
        elif tag == "meta" and attrs.get("name") == "description":
            self.description = attrs.get("content", "")
        elif tag == "meta" and attrs.get("name") == "robots" and "noindex" in attrs.get("content", ""):
            self.noindex = True

    def handle_endtag(self, tag):
        if tag == "title" and self._in_title:
            self._in_title = False
            self._title_done = True  # ignore later <title>s, e.g. inside SVG charts

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def share_key(relative: Path) -> str:
    """about.html -> about, projects/x.html -> projects-x (matches _layouts/default.html)."""
    return relative.with_suffix("").as_posix().replace("/", "-")


def card_html(title: str, description: str) -> str:
    title = html.escape(title)
    description = html.escape(description)
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    width: 1200px; height: 630px; overflow: hidden;
    font-family: 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
    color: #ffffff; display: flex; flex-direction: column;
    padding: 64px 80px 56px 96px; position: relative;
  }}
  body::before {{
    content: ""; position: absolute; left: 0; top: 0; bottom: 0;
    width: 16px; background: #3498db;
  }}
  .brand {{ display: flex; align-items: center; gap: 18px; font-size: 30px; font-weight: 600; }}
  .badge {{
    width: 64px; height: 64px; border-radius: 14px; background: #ffffff; color: #2c3e50;
    display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 28px;
  }}
  .main {{ margin-top: auto; margin-bottom: auto; }}
  h1 {{ font-size: 76px; line-height: 1.1; font-weight: 700; letter-spacing: -1px; max-width: 1000px; }}
  p {{ margin-top: 24px; font-size: 32px; line-height: 1.4; color: #d6e2ec; max-width: 980px;
       display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }}
  .address {{ font-size: 26px; color: #9fd0f5; }}
</style></head>
<body>
  <div class="brand"><div class="badge">MS</div>{SITE_NAME}</div>
  <div class="main"><h1>{title}</h1><p>{description}</p></div>
  <div class="address">{SITE_ADDRESS}</div>
</body></html>"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--channel", help="Use an installed browser, e.g. 'chrome' or 'msedge'.")
    args = parser.parse_args()

    if not SITE.is_dir():
        print("No _site folder: run `bundle exec jekyll build` first.", file=sys.stderr)
        return 1

    pages = []
    for path in sorted(SITE.rglob("*.html")):
        relative = path.relative_to(SITE)
        if relative.as_posix() in SKIP:
            continue
        head = HeadReader()
        head.feed(path.read_text(encoding="utf-8"))
        if head.noindex:
            continue
        title = head.title.strip()
        suffix = f" | {SITE_NAME}"
        if title.endswith(suffix):
            title = title[: -len(suffix)]
        if title in ("", "Home", SITE_NAME):
            title = SITE_NAME
        pages.append((share_key(relative), title, head.description.strip()))

    OUTPUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel=args.channel) if args.channel else p.chromium.launch()
        page = browser.new_page(viewport={"width": 1200, "height": 630})
        for key, title, description in pages:
            page.set_content(card_html(title, description))
            target = OUTPUT / f"{key}.png"
            page.screenshot(path=str(target))
            print(f"saved {target.relative_to(ROOT)}  ({title})")
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
