"""Real-browser check for the landing page (Tri's review, 17 Nov).

Signed-out visitors see the landing at /, write their need, and land in Find a mentor
with it after signing in. Signed-in people skip the landing. Needs API :8039
(MENTORA_DEMO_AUTH=1) and the production web server :3039.

    uv run --project backend python backend/tests/e2e/browser_landing.py
"""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
OUT = Path(
    os.getenv(
        "MENTORA_E2E_OUT",
        Path(__file__).resolve().parents[3] / "docs/pa4-implementation/screenshots",
    )
)
OUT.mkdir(parents=True, exist_ok=True)


def main():
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_context(viewport={"width": 1440, "height": 900}).new_page()
        page.on("pageerror", lambda err: errors.append(str(err)))

        # 1. Signed out: the landing, with the need card as the first thing to do.
        page.goto(BASE + "/")
        need = page.get_by_test_id("landing-need")
        expect(need).to_be_visible()
        expect(page.get_by_role("link", name="Sign in").first).to_be_visible()
        expect(page.get_by_role("button", name="Browse mentors")).to_be_visible()
        page.screenshot(path=str(OUT / "landing-desktop.png"), full_page=True)
        print("ok  signed-out visitors see the landing")

        # 2. An example fills the card; the words survive sign-in into discovery.
        need.get_by_role("button", name="IELTS speaking part 2").click()
        expect(page.get_by_label("What are you stuck on?")).to_have_value(
            "IELTS speaking part 2"
        )
        page.get_by_role("button", name="Find my mentor").click()
        page.wait_for_url("**/login?next=*")
        page.get_by_role("group", name="Local demo accounts").get_by_role(
            "button", name="Anh Tri (demo)"
        ).click()
        expect(page).to_have_url(BASE + "/discover?goal=IELTS+speaking+part+2")
        expect(page.get_by_label("What are you stuck on?")).to_have_value(
            "IELTS speaking part 2"
        )
        print("ok  the need is carried through sign-in into Find a mentor")

        # 3. Signed in: / goes straight to the person's home.
        page.goto(BASE + "/")
        page.wait_for_url(BASE + "/discover")
        print("ok  signed-in people skip the landing")

        # 4. Mobile: no horizontal overflow.
        mobile = browser.new_context(
            viewport={"width": 390, "height": 844}, is_mobile=True
        ).new_page()
        mobile.goto(BASE + "/")
        expect(mobile.get_by_test_id("landing-need")).to_be_visible()
        width = mobile.evaluate("document.documentElement.scrollWidth")
        assert width <= 390, f"horizontal overflow on mobile: {width}px"
        mobile.screenshot(path=str(OUT / "landing-mobile.png"), full_page=True)
        print("ok  390px mobile")

        assert not errors, errors
        browser.close()
    print("PASS browser_landing")


if __name__ == "__main__":
    main()
