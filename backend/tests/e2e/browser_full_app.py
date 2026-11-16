"""S4-39: resources, review, progress and admin browser journeys.

Blocked until the feature owners deliver real routes and APIs. This script does
not simulate those journeys. It probes the integrated revision and exits with
status 2 while required dependencies are missing, so a blocked run cannot be
mistaken for a pass.

Agreed route/API names must be updated with the dependency owners before the
real scenarios are added.
"""

import json
import sys
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs/test/evidence/S4-39"
BASE = "http://127.0.0.1:3039"
API = "http://127.0.0.1:8039"

REQUIRED_PAGES = {
    "resources": "/resources",
    "reviews": "/reviews",
    "progress": "/progress",
    "admin": "/admin",
}
REQUIRED_APIS = {
    "resources": "/api/resources",
    "reviews": "/api/reviews",
    "progress": "/api/progress",
    "admin": "/api/admin",
}


def probe_report():
    with urllib.request.urlopen(API + "/openapi.json", timeout=10) as response:
        paths = json.load(response)["paths"]
    api_status = {name: path in paths for name, path in REQUIRED_APIS.items()}

    page_status = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        for name, path in REQUIRED_PAGES.items():
            response = page.goto(BASE + path)
            page_status[name] = response.status if response else None
        page.screenshot(path=str(OUT / "blocked-app-routes.png"), full_page=True)
        browser.close()

    missing = [
        name
        for name in REQUIRED_PAGES
        if page_status[name] != 200 or not api_status[name]
    ]
    return api_status, page_status, missing


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        api_status, page_status, missing = probe_report()
    except Exception as error:
        print(f"BLOCKED: integrated stack unavailable: {error}")
        return 2

    (OUT / "probe.json").write_text(
        json.dumps(
            {"api": api_status, "pages": page_status, "missing": missing}, indent=2
        )
    )
    if missing:
        print("BLOCKED: missing real journeys for " + ", ".join(missing))
        print("API present: " + json.dumps(api_status))
        print("Page status: " + json.dumps(page_status))
        return 2

    print(
        "READY: resource, review, progress and admin routes exist; "
        "add the real user journeys before claiming S4-39."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
