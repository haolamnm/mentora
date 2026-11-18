"""Real browser acceptance check; API and production Next server must be running."""

import json
from pathlib import Path

from connections_seed import accept_connections
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs/analysis-and-design/screenshots/pa3"
OUT.mkdir(parents=True, exist_ok=True)
BASE = "http://127.0.0.1:3039"


def sign_in(page, account):
    """Switch account through the real sign-in page (demo accounts, local only)."""
    page.context.clear_cookies()
    page.goto(BASE + "/login?next=%2Fbooking")
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(BASE + "/booking")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(
            viewport={"width": 1440, "height": 1050}, accept_downloads=True
        )
        # Spec 008: learners book only mentors who accepted them.
        accept_connections(
            context, [("learner-tri", "mentor-hao"), ("learner-minh", "mentor-hao")]
        )
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        sign_in(page, "Anh Tri (demo)")
        expect(page.get_by_role("heading", name="Mentor availability")).to_be_visible()
        slot = page.locator('[data-testid="slot"][data-state="available"]').first
        slot.click()
        expect(page.get_by_role("status")).to_contain_text("held for you")
        page.get_by_label("Session topic", exact=True).fill(
            "Browser acceptance: AVL rotations"
        )
        page.get_by_label("Questions for your mentor").fill(
            "Please explain left-right and right-left cases."
        )
        expect(page.get_by_role("button", name="Confirm booking")).to_be_enabled()
        page.screenshot(path=str(OUT / "booking-held.png"), full_page=True)
        page.get_by_role("button", name="Confirm booking").click()
        expect(page.get_by_role("status")).to_contain_text("Booking confirmed")
        booking = (
            page.get_by_test_id("booking")
            .filter(has_text="Browser acceptance: AVL rotations")
            .first
        )
        expect(booking).to_contain_text("confirmed")
        booking.scroll_into_view_if_needed()
        page.screenshot(path=str(OUT / "booking-confirmed.png"), full_page=True)
        with page.expect_download() as download_info:
            booking.get_by_role("link", name="Download calendar").click()
        download = download_info.value
        assert "BEGIN:VEVENT" in Path(download.path()).read_text()
        page.reload()
        booking = (
            page.get_by_test_id("booking")
            .filter(has_text="Browser acceptance: AVL rotations")
            .first
        )
        expect(booking).to_be_visible()
        expect(booking).to_contain_text("confirmed")
        page.screenshot(path=str(OUT / "booking-persisted.png"), full_page=True)
        sign_in(page, "Minh Tran (demo)")
        expect(
            page.locator('[data-testid="booking"]').filter(
                has_text="Browser acceptance: AVL rotations"
            )
        ).to_have_count(0)
        sign_in(page, "Hao Lam (demo)")
        expect(page.get_by_role("heading", name="Publish availability")).to_be_visible()
        expect(
            page.get_by_test_id("booking")
            .filter(has_text="Browser acceptance: AVL rotations")
            .first
        ).to_be_visible()
        page.screenshot(path=str(OUT / "booking-mentor.png"), full_page=True)
        sign_in(page, "Anh Tri (demo)")
        booking = (
            page.get_by_test_id("booking")
            .filter(has_text="Browser acceptance: AVL rotations")
            .first
        )
        # Earlier runs on the same disposable DB can leave rows with this topic.
        open_rows = (
            page.get_by_test_id("booking")
            .filter(has_text="Browser acceptance: AVL rotations")
            .filter(has=page.get_by_role("button", name="Cancel booking"))
        )
        expect(booking).to_be_visible()
        before = open_rows.count()
        booking.get_by_role("button", name="Cancel booking").click()
        booking.get_by_role("button", name="Yes, cancel").click()
        expect(page.get_by_role("status")).to_contain_text("Booking cancelled")
        expect(open_rows).to_have_count(before - 1)
        page.screenshot(path=str(OUT / "booking-cancelled.png"), full_page=True)
        page.set_viewport_size({"width": 390, "height": 844})
        page.evaluate("window.scrollTo(0,0)")
        assert page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        ), "Mobile page overflows"
        page.screenshot(path=str(OUT / "booking-mobile.png"), full_page=True)
        assert not errors, errors
        report = {
            "result": "passed",
            "browser": "Chromium",
            "checks": [
                "hold",
                "confirm",
                "database-backed refresh",
                "calendar download",
                "other learner isolation",
                "mentor participant view",
                "cancel",
                "390px mobile overflow",
                "no browser exceptions",
            ],
        }
        (ROOT / "deliverables/pa3-demo/browser-result.json").write_text(
            json.dumps(report, indent=2) + "\n"
        )
        print(json.dumps(report))
        context.close()
        browser.close()


if __name__ == "__main__":
    main()
