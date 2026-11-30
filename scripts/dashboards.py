"""Shared helpers for the scripts that open the live Shiny dashboards."""

import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "_projects"

WAKE_TIMEOUT_MS = 120_000  # shinyapps.io can take a while to wake a sleeping app
SETTLE_SECONDS = 4  # let charts finish drawing after Shiny goes idle


def front_matter_value(markdown: Path, key: str) -> str | None:
    """Read a simple `key: value` line from the front matter between the first two `---` lines."""
    text = markdown.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return None
    for line in match.group(1).splitlines():
        name, _, value = line.partition(":")
        if name.strip() == key:
            value = value.split(" #")[0].strip().strip("\"'")
            return value or None
    return None


def projects_with_dashboards() -> list[tuple[str, str]]:
    """(project file name, live_url) for every project that has a live dashboard."""
    found = [(p.stem, front_matter_value(p, "live_url")) for p in sorted(PROJECTS.glob("*.md"))]
    return [(name, url) for name, url in found if url]


def wait_for_shiny(page) -> None:
    """Wait until the Shiny app has connected, rendered its visible outputs and gone idle."""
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


def launch_browser(playwright, channel: str | None = None):
    """Playwright's own Chromium, or an installed browser such as 'chrome' or 'msedge'."""
    return playwright.chromium.launch(channel=channel) if channel else playwright.chromium.launch()
