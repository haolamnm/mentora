"""Measure the hosted site with reads only: search time (NFR-05) and first paint.

    uv run --project backend python backend/tests/campaign/hosted.py            # print
    uv run --project backend python backend/tests/campaign/hosted.py --record   # keep as evidence

It signs in as a demo learner, which adds one session row, and writes nothing else.
Wake the Supabase project first: the free plan pauses it after a week without use.
"""

import json
import statistics
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
from playwright.sync_api import sync_playwright

SITE = "https://mentora-vn.vercel.app"
READS = ["/api/mentors?goal=AVL%20trees", "/api/bookings", "/api/feed", "/api/me"]
PAGES = ["/", "/login", "/learn"]
OUT = Path(__file__).resolve().parents[3] / "docs/test/evidence/PA5"


def main() -> int:
    with httpx.Client(base_url=SITE, timeout=60, headers={"Origin": SITE}) as client:
        began = time.monotonic()
        health = client.get("/api/health")
        first = round(time.monotonic() - began, 2)
        if health.status_code != 200:
            print(f"The site answers HTTP {health.status_code}. Is Supabase paused?")
            return 1
        client.post(
            "/api/demo/login", json={"user_id": "learner-tri"}
        ).raise_for_status()
        reads = {}
        for path in READS:
            if client.get(path).status_code == 404:
                reads[path] = "not in the deployed version"
                continue
            times = []
            for _ in range(20):
                began = time.monotonic()
                client.get(path).raise_for_status()
                times.append((time.monotonic() - began) * 1000)
            times.sort()
            reads[path] = {
                "median_ms": round(statistics.median(times)),
                "p95_ms": round(times[18]),
            }
    paints = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for path in PAGES:
            page = browser.new_page()
            page.goto(SITE + path)
            page.locator("h1, h2").first.wait_for()
            paints[path] = round(
                page.evaluate(
                    "performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? -1"
                )
            )
            page.close()
        browser.close()
    result = {
        "at": datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d %H:%M:%S"),
        "site": SITE,
        "first_request_seconds": first,
        "reads": reads,
        "first_contentful_paint_ms": paints,
        "note": "Times include the network between the test computer and the site.",
    }
    print(json.dumps(result, indent=1))
    if "--record" in sys.argv:
        (OUT / "hosted.json").write_text(json.dumps(result, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
