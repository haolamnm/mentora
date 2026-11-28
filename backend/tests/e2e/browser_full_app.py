"""S4-39: resources, review, progress and admin browser journeys.

The review/progress half runs against the local-only S4-35/S4-28 implementation.
Resource sharing and administration still depend on S4-30/S4-26/S4-27/S4-16/
S4-36, so the script reports them as blocked instead of inventing a pass.
"""

import json
import sys
import urllib.request
from pathlib import Path

from connections_seed import accept_connections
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
    "reviews": "/api/reviews/eligible",
    "progress": "/api/progress",
    "admin": "/api/admin/credentials",
}


def api(page, path, method="GET", body=None):
    return page.evaluate(
        """async ({path, method, body}) => {
            const response = await fetch(path, {
                method,
                cache: 'no-store',
                credentials: 'same-origin',
                headers: body ? {'Content-Type': 'application/json'} : undefined,
                body: body ? JSON.stringify(body) : undefined,
            });
            const text = await response.text();
            let data;
            try { data = JSON.parse(text); } catch { data = text; }
            return {status: response.status, data};
        }""",
        {"path": path, "method": method, "body": body},
    )


def probe_routes():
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
        browser.close()
    return api_status, page_status


def run_review_progress(page):
    accept_connections(None, [("learner-tri", "mentor-hao")], base=BASE)
    assert (
        api(page, "/api/demo/login", "POST", {"user_id": "learner-tri"})["status"]
        == 200
    )
    slots = api(page, "/api/slots")["data"]
    slot = next(row for row in slots if row["state"] == "available")
    assert api(page, f"/api/slots/{slot['id']}/hold", "POST")["status"] == 200
    booking = api(
        page,
        "/api/bookings",
        "POST",
        {"slot_id": slot["id"], "topic": "S4-39 review and progress"},
    )
    assert booking["status"] == 201, booking
    booking_id = booking["data"]["id"]

    workspace = api(page, f"/api/bookings/{booking_id}/workspace", "POST")
    assert workspace["status"] == 200, workspace
    workspace_id = workspace["data"]["id"]
    assert (
        api(
            page,
            f"/api/workspaces/{workspace_id}/notes",
            "PUT",
            {
                "expected_version": 0,
                "notes": "AVL rotations preserve balance and rewire pointers.",
            },
        )["status"]
        == 200
    )
    assert (
        api(page, f"/api/workspaces/{workspace_id}/complete", "POST")["status"] == 200
    )

    before_reputation = api(page, "/api/mentors/mentor-hao/reputation")
    assert before_reputation["status"] == 200
    before_count = before_reputation["data"]["review_count"]

    eligible = api(page, "/api/reviews/eligible")
    assert eligible["status"] == 200
    assert booking_id in [row["booking_id"] for row in eligible["data"]]

    created = api(
        page,
        f"/api/bookings/{booking_id}/reviews",
        "POST",
        {
            "clarity_rating": 5,
            "patience_rating": 4,
            "punctuality_rating": 3,
            "comment": "Clear, patient and on time.",
        },
    )
    assert created["status"] == 201, created
    assert api(page, "/api/reviews/eligible")["data"] == []
    duplicate = api(
        page,
        f"/api/bookings/{booking_id}/reviews",
        "POST",
        {
            "clarity_rating": 5,
            "patience_rating": 5,
            "punctuality_rating": 5,
        },
    )
    assert duplicate["status"] == 409, duplicate

    reputation = api(page, "/api/mentors/mentor-hao/reputation")
    assert reputation["status"] == 200
    assert reputation["data"]["review_count"] == before_count + 1
    assert 1 <= reputation["data"]["overall"] <= 5

    progress = api(page, "/api/progress")
    assert progress["status"] == 200
    summary = progress["data"]
    assert summary["completed_sessions"] >= 1
    assert summary["study_hours"] >= 1.0
    assert "S4-39 review and progress" in summary["topics"]

    page.reload()
    assert api(page, "/api/progress")["data"]["completed_sessions"] >= 1
    assert (
        api(page, "/api/mentors/mentor-hao/reputation")["data"]["review_count"]
        == before_count + 1
    )

    assert (
        api(page, "/api/demo/login", "POST", {"user_id": "learner-minh"})["status"]
        == 200
    )
    outsider_progress = api(page, "/api/progress")
    assert outsider_progress["data"]["completed_sessions"] == 0
    outsider_review = api(
        page,
        f"/api/bookings/{booking_id}/reviews",
        "POST",
        {
            "clarity_rating": 5,
            "patience_rating": 5,
            "punctuality_rating": 5,
        },
    )
    assert outsider_review["status"] == 404, outsider_review

    return {
        "booking_id": booking_id,
        "review_created": created["status"],
        "duplicate_review": duplicate["status"],
        "reputation": reputation["data"],
        "progress": summary,
        "outsider_review": outsider_review["status"],
        "persisted_after_reload": True,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    api_status, page_status = probe_routes()

    review_progress = None
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.goto(BASE + "/learn")
        if api_status["reviews"] and api_status["progress"]:
            review_progress = run_review_progress(page)
        page.screenshot(path=str(OUT / "review-progress.png"), full_page=True)
        browser.close()

    missing_backend = [name for name in REQUIRED_APIS if not api_status[name]]
    missing_pages = [name for name in REQUIRED_PAGES if page_status[name] != 200]
    report = {
        "api": api_status,
        "pages": page_status,
        "missing_backend": missing_backend,
        "missing_pages": missing_pages,
        "review_progress": review_progress,
    }
    (OUT / "probe.json").write_text(json.dumps(report, indent=2))

    if missing_backend or missing_pages:
        print("BLOCKED: missing browser journeys")
        print("Missing backend: " + ", ".join(missing_backend or ["none"]))
        print("Missing UI pages: " + ", ".join(missing_pages or ["none"]))
        if review_progress:
            print("REVIEW/PROGRESS API PASS: " + json.dumps(review_progress))
        print("API present: " + json.dumps(api_status))
        print("Page status: " + json.dumps(page_status))
        return 2

    print("READY: all required routes exist; finish the real UI journeys for S4-39.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
