"""Real-browser check for spec 008: ask to connect → mentor accepts → book.

Needs API :8039 (MENTORA_DEMO_AUTH=1) and the production web server :3039 on a
disposable database. Connections now persist in PostgreSQL, so both accounts take
turns in one browser context and the server returns the same rows.

    uv run --project backend python backend/tests/e2e/browser_connections.py
"""

import os
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import Page, expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
OUT = Path(
    os.getenv(
        "MENTORA_E2E_OUT",
        Path(__file__).resolve().parents[3] / "docs/pa4-implementation/screenshots",
    )
)
OUT.mkdir(parents=True, exist_ok=True)
BOOKING = "/booking?mentor=mentor-hao&course=CS162&topic=AVL+rotations"


def sign_in(page: Page, account: str, path: str):
    page.context.clear_cookies()
    page.goto(BASE + "/login?next=" + quote(path, safe=""))
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(lambda url: url.startswith(BASE + path.split("?")[0]))


def main():
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_context(viewport={"width": 1440, "height": 1000}).new_page()
        page.on("pageerror", lambda err: errors.append(str(err)))

        # 1. Not connected: no times, no booking form, only "Ask to connect".
        sign_in(page, "Anh Tri (demo)", BOOKING)
        gate = page.get_by_test_id("connect-gate")
        expect(gate).to_have_attribute("data-state", "none")
        expect(page.get_by_test_id("slot")).to_have_count(0)
        expect(page.get_by_role("button", name="Confirm booking")).to_have_count(0)
        page.screenshot(path=str(OUT / "connect-gate.png"), full_page=True)
        page.get_by_role("button", name="Ask to connect with Hao").click()
        expect(gate).to_have_attribute("data-state", "pending")
        expect(gate).to_contain_text("Waiting for Hao Lam to accept")
        print("ok  learner must ask first; request is pending")

        # 2. Mentor sees the request with the learner's need and accepts.
        sign_in(page, "Hao Lam (demo)", "/connections")
        request = page.get_by_test_id("incoming-request")
        badge = page.get_by_test_id("network-badge")
        expect(badge).to_have_text("1")
        expect(request).to_contain_text("Anh Tri (demo)")
        expect(request).to_contain_text("AVL rotations")
        expect(request).to_contain_text("For CS162")
        page.screenshot(path=str(OUT / "connect-mentor-inbox.png"), full_page=True)
        request.get_by_role("button", name="Accept").click()
        expect(page.get_by_role("status")).to_contain_text(
            "can now see your open times"
        )
        expect(page.get_by_test_id("connected-learner")).to_contain_text("Anh Tri")
        expect(badge).to_have_count(0)
        page.screenshot(path=str(OUT / "network-mentor.png"), full_page=True)
        print("ok  mentor accepts from My network; the navbar badge clears")

        # 3. Learner now sees Hao's open times and the booking form.
        sign_in(page, "Anh Tri (demo)", BOOKING)
        expect(page.get_by_test_id("connect-gate")).to_have_count(0)
        expect(page.get_by_test_id("slot").first).to_be_visible()
        expect(page.get_by_role("button", name="Confirm booking")).to_be_visible()
        page.goto(BASE + "/connections")
        expect(page.get_by_test_id("my-request")).to_have_attribute(
            "data-state", "accepted"
        )
        # The isolated seed has one mentor, already connected, so the suggested
        # section is legitimately empty rather than filled with invented people.
        page.screenshot(path=str(OUT / "network-learner.png"), full_page=True)
        # The feed shows the same network: count on the me-card, connect in place.
        page.goto(BASE + "/feed")
        expect(page.get_by_test_id("feed-network")).to_contain_text("1 connection")
        print("ok  accepted learner can see times and book")

        # 4. A second learner is still gated; decline shows a clear state.
        sign_in(page, "Minh Tran (demo)", BOOKING)
        page.get_by_role("button", name="Ask to connect with Hao").click()
        sign_in(page, "Hao Lam (demo)", "/connections")
        page.get_by_test_id("incoming-request").get_by_role(
            "button", name="Decline"
        ).click()
        sign_in(page, "Minh Tran (demo)", BOOKING)
        expect(page.get_by_test_id("connect-gate")).to_have_attribute(
            "data-state", "declined"
        )
        expect(page.get_by_test_id("slot")).to_have_count(0)
        print("ok  declined learner stays gated and can ask again")

        # 5. Mobile: no horizontal overflow on the mentor inbox.
        page.set_viewport_size({"width": 390, "height": 844})
        sign_in(page, "Hao Lam (demo)", "/connections")
        assert page.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        ), "mobile overflow"
        print("ok  390px mobile")

        assert not errors, errors
        browser.close()
    print("PASS browser_connections")


if __name__ == "__main__":
    main()
