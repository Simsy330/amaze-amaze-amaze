"""Take a screenshot of each project's live dashboard.

For every file in _projects/ that has a `live_url`, this opens the dashboard in a
headless browser, waits for the Shiny app to finish loading, and saves
assets/projects/<project-file-name>.png (1280x720), then makes the smaller WebP
versions the site loads (see make_thumbnails.py). The site uses them
automatically on the project card and project page.

Run locally:   python scripts/screenshot_dashboards.py [--channel chrome]
               (needs: pip install playwright pillow)
In GitHub:     Actions > Dashboard screenshots > Run workflow.
"""

import argparse
import sys

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

from dashboards import ROOT, WAKE_TIMEOUT_MS, launch_browser, projects_with_dashboards, wait_for_shiny
from make_thumbnails import make_thumbnails

OUTPUT = ROOT / "assets" / "projects"
WIDTH, HEIGHT = 1280, 720


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--channel", help="Use an installed browser, e.g. 'chrome' or 'msedge'.")
    args = parser.parse_args()

    projects = projects_with_dashboards()
    if not projects:
        print("No projects with a live_url found.")
        return 0

    OUTPUT.mkdir(parents=True, exist_ok=True)
    failures = 0

    with sync_playwright() as p:
        browser = launch_browser(p, args.channel)
        context = browser.new_context(
            viewport={"width": WIDTH, "height": HEIGHT},
            device_scale_factor=1,
            color_scheme="light",
        )
        for name, url in projects:
            page = context.new_page()
            target = OUTPUT / f"{name}.png"
            print(f"{name}: opening {url}")
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=WAKE_TIMEOUT_MS)
                wait_for_shiny(page)
                page.screenshot(path=str(target))
                print(f"{name}: saved {target.relative_to(ROOT)}")
            except PlaywrightTimeout:
                failures += 1
                print(f"{name}: timed out waiting for the dashboard; kept any existing screenshot", file=sys.stderr)
            finally:
                page.close()
        browser.close()

    make_thumbnails()
    return 1 if failures == len(projects) else 0


if __name__ == "__main__":
    sys.exit(main())
