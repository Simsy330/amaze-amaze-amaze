"""Check every live dashboard for errors.

Opens each project's `live_url`, waits for the Shiny app to load, then clicks
through every tab and looks for Shiny error messages and failed outputs.
Prints a Markdown report and exits with 1 if any problem is found, so the
GitHub Action can open an issue.

Run locally:  python scripts/check_dashboards.py [--channel chrome] [--report report.md]
In GitHub:    .github/workflows/dashboard-health.yml runs it every Monday.
"""

import argparse
import sys
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

from dashboards import WAKE_TIMEOUT_MS, launch_browser, projects_with_dashboards, wait_for_shiny

TAB_TIMEOUT_MS = 60_000

# Visible Shiny errors: red error text in outputs, plus the "disconnected" overlay
FIND_ERRORS = """() => {
  const visible = el => el.offsetParent !== null;
  const errors = [...document.querySelectorAll('.shiny-output-error')]
    .filter(el => visible(el) && !el.classList.contains('shiny-output-error-validation'))
    .map(el => {
      const id = el.id ? `output "${el.id}"` : 'an unnamed output';
      const text = (el.innerText || '').trim().replace(/\\s+/g, ' ').slice(0, 160);
      return `${id}: ${text || 'error'}`;
    });
  if (document.getElementById('shiny-disconnected-overlay')) errors.push('App disconnected');
  return errors;
}"""


def tab_names(page) -> list[str]:
    return page.evaluate(
        "() => [...document.querySelectorAll('.nav-link')]"
        "  .filter(a => a.offsetParent !== null)"
        "  .map(a => a.innerText.trim()).filter(Boolean)"
    )


def check(page, url: str) -> list[str]:
    """Return a list of problems found on one dashboard."""
    problems = []
    try:
        page.goto(url, wait_until="domcontentloaded", timeout=WAKE_TIMEOUT_MS)
        wait_for_shiny(page)
    except PlaywrightTimeout:
        return ["The app didn't finish loading within 2 minutes."]

    tabs = tab_names(page) or ["(single page)"]
    for tab in tabs:
        if tab != "(single page)":
            try:
                page.locator(".nav-link", has_text=tab).first.click()
                wait_for_shiny(page)
            except (PlaywrightTimeout, PlaywrightError):
                problems.append(f"**{tab}** tab: didn't finish loading.")
                continue
        for error in page.evaluate(FIND_ERRORS):
            problems.append(f"**{tab}** tab: {error}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--channel", help="Use an installed browser, e.g. 'chrome' or 'msedge'.")
    parser.add_argument("--report", help="Also write the Markdown report to this file.")
    args = parser.parse_args()

    projects = projects_with_dashboards()
    lines = ["## Dashboard health check", ""]
    total = 0

    with sync_playwright() as p:
        browser = launch_browser(p, args.channel)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        context.set_default_timeout(TAB_TIMEOUT_MS)
        for name, url in projects:
            page = context.new_page()
            print(f"{name}: checking {url}", file=sys.stderr)
            problems = check(page, url)
            page.close()
            total += len(problems)
            if problems:
                lines.append(f"### ❌ {name} ({len(problems)} problem{'s' if len(problems) != 1 else ''})")
                lines.append(f"{url}")
                lines.append("")
                lines += [f"- {problem}" for problem in problems]
            else:
                lines.append(f"### ✅ {name}: no errors on any tab")
                lines.append(f"{url}")
            lines.append("")
        browser.close()

    report = "\n".join(lines)
    print(report)
    if args.report:
        Path(args.report).write_text(report, encoding="utf-8")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
