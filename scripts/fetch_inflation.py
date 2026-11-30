"""Download UK CPI inflation data from the ONS for the Explore page.

Fetches two Office for National Statistics series and writes a compact
_data/cpi.json. Jekyll publishes it as assets/data/cpi.json, which explore.html loads:
  - D7G7: CPI 12-month inflation rate, monthly (%)
  - D7BT: CPI index (2015 = 100), monthly and annual averages

Run:  python scripts/fetch_inflation.py     (no extra packages needed)
ONS publishes new figures monthly; rerun after a release to update the page.
"""

import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "_data" / "cpi.json"
SERIES_URL = "https://www.ons.gov.uk/economy/inflationandpriceindices/timeseries/{}/mm23/data"
MONTHS = {m: i for i, m in enumerate(
    ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"], start=1)}


def fetch(series: str) -> dict:
    request = urllib.request.Request(SERIES_URL.format(series), headers={"User-Agent": "portfolio-data-fetch"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def monthly(data: dict) -> list[list]:
    """[["1989-01", 4.9], ...] from the ONS 'months' list ("1989 JAN")."""
    rows = []
    for item in data["months"]:
        year, month = item["date"].split()
        rows.append([f"{year}-{MONTHS[month]:02d}", float(item["value"])])
    return rows


def main() -> int:
    rate = fetch("d7g7")
    index = fetch("d7bt")
    index_months = monthly(index)

    payload = {
        "source": "Office for National Statistics, Consumer price inflation (MM23): "
                  "series D7G7 (CPI annual rate) and D7BT (CPI index, 2015=100)",
        "source_url": "https://www.ons.gov.uk/economy/inflationandpriceindices",
        "licence": "Open Government Licence v3.0",
        "released": rate["description"]["releaseDate"][:10],
        "next_release": rate["description"].get("nextRelease", ""),
        "retrieved": date.today().isoformat(),
        "rate_monthly": monthly(rate),
        "index_annual": {item["date"]: float(item["value"]) for item in index["years"]},
        "index_latest": {"month": index_months[-1][0], "value": index_months[-1][1]},
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    first, last = payload["rate_monthly"][0][0], payload["rate_monthly"][-1][0]
    print(f"saved {OUTPUT.relative_to(ROOT)}: {len(payload['rate_monthly'])} months ({first} to {last}), "
          f"{OUTPUT.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
