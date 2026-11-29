"""Take a screenshot of each project's live dashboard.

For every file in _projects/ that has a `live_url`, this opens the dashboard in a
headless browser, waits for the Shiny app to finish loading, and saves
assets/projects/<project-file-name>.png (1280x720). The site uses that image
automatically on the project card and project page.

Run locally:   python scripts/screenshot_dashboards.py [--channel chrome]
In GitHub:     .github/workflows/dashboard-screenshots.yml runs it weekly.
"""

import argparse
import re
import sys
import time
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "_projects"
OUTPUT = ROOT / "assets" / "projects"

WIDTH, HEIGHT = 1280, 720
WAKE_TIMEOUT_MS = 120_000  # shinyapps.io can take a while to wake a sleeping app
SETTLE_SECONDS = 4  # let charts finish drawing after Shiny goes idle


def live_url(markdown: Path) -> str | None:
    """Read `live_url:` from the front matter between the first two `---` lines."""
    text = markdown.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return None
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        if key.strip() == "live_url":
            value = value.split(" #")[0].strip().strip("\"'")
            return value or None
    return None


def wait_for_shiny(page) -> None:
    """Wait until the Shiny app has connected, rendered its outputs and gone idle."""
    page.wait_for_function(
        "() => window.Shiny && window.Shiny.shinyapp && window.Shiny.shinyapp.isConnected()",
        timeout=WAKE_TIMEOUT_MS,
    )
    # Outputs on hidden tabs keep the 'recalculating' class until shown, so only
    # wait for the ones that are actually visible.
    page.wait_for_function(
        "() => !document.documentElement.classList.contains('shiny-busy')"
        " && [...document.querySelectorAll('.recalculating')]"
        "      .every(el => el.offsetParent === null)",
        timeout=WAKE_TIMEOUT_MS,
    )
    time.sleep(SETTLE_SECONDS)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--channel",
        help="Use an installed browser instead of Playwright's own, e.g. 'chrome' or 'msedge'.",
    )
    args = parser.parse_args()

    projects = [(p.stem, live_url(p)) for p in sorted(PROJECTS.glob("*.md"))]
    projects = [(name, url) for name, url in projects if url]
    if not projects:
        print("No projects with a live_url found.")
        return 0

    OUTPUT.mkdir(parents=True, exist_ok=True)
    failures = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(channel=args.channel) if args.channel else p.chromium.launch()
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

    return 1 if failures == len(projects) else 0


if __name__ == "__main__":
    sys.exit(main())
