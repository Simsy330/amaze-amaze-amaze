"""Save the CV page as assets/cv.pdf.

Opens the CV page of a running copy of the site in a headless browser and prints
it to an A4 PDF using the site's print styles. The CV page links to the file
when it exists.

Run locally (with `bundle exec jekyll serve --port 8765` running):
    python scripts/make_cv_pdf.py --channel chrome
In GitHub: .github/workflows/cv-pdf.yml runs it whenever the CV changes on dev.
"""

import argparse
import sys

from playwright.sync_api import sync_playwright

from dashboards import ROOT, launch_browser

OUTPUT = ROOT / "assets" / "cv.pdf"
DEFAULT_URL = "http://localhost:8765/amaze-amaze-amaze/cv.html"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default=DEFAULT_URL, help=f"CV page address (default {DEFAULT_URL}).")
    parser.add_argument("--channel", help="Use an installed browser, e.g. 'chrome' or 'msedge'.")
    args = parser.parse_args()

    with sync_playwright() as p:
        browser = launch_browser(p, args.channel)
        page = browser.new_page(color_scheme="light")
        response = page.goto(args.url, wait_until="networkidle")
        if not response or not response.ok:
            print(f"Couldn't open {args.url} (is the site running?)", file=sys.stderr)
            return 1
        page.emulate_media(media="print")
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        page.pdf(
            path=str(OUTPUT),
            format="A4",
            print_background=False,
            margin={"top": "18mm", "bottom": "18mm", "left": "16mm", "right": "16mm"},
        )
        browser.close()

    print(f"saved {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
