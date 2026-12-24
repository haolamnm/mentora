"""Real-browser check for spec 008: ask to connect -> mentor accepts -> book -> gate.

Needs API :8039 (MENTORA_DEMO_AUTH=1) and the production web server :3039 on a
disposable database. Uses real /api/connections persistence and independent browser
contexts for learners and the mentor.

    uv run --project backend python backend/tests/e2e/browser_connections.py
"""

import os
import re
from pathlib import Path
from urllib.parse import quote

from connections_seed import clear_connections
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
    clear_connections(["learner-tri", "learner-minh"], base=BASE)
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        tri_ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        hao_ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        minh_ctx = browser.new_context(viewport={"width": 1440, "height": 1000})

        tri = tri_ctx.new_page()
        hao = hao_ctx.new_page()
        minh = minh_ctx.new_page()
        for p in (tri, hao, minh):
            p.on("pageerror", lambda err: errors.append(str(err)))

        # Grab one of Hao's future slot IDs as Hao to prove the server blocks direct holds.
        sign_in(hao, "Hao Lam (demo)", "/connections")
        hao_slots = hao.evaluate(
            "async () => (await fetch('/api/slots', {cache: 'no-store'})).json()"
        )
        assert hao_slots, "Hao needs at least one seeded future slot"
        hao_slot_id = hao_slots[0]["id"]

        # 1. Not connected: no times, no booking form, no Sample label, server blocks hold.
        sign_in(tri, "Anh Tri (demo)", BOOKING)
        gate = tri.get_by_test_id("connect-gate")
        expect(gate).to_have_attribute("data-state", "none")
        expect(tri.get_by_test_id("slot")).to_have_count(0)
        expect(tri.get_by_role("button", name="Confirm booking")).to_have_count(0)
        expect(gate.get_by_text("Sample", exact=True)).to_have_count(0)
        blocked = tri.evaluate(
            """async (slotId) => {
                const slots = await fetch('/api/slots', {cache: 'no-store'});
                const hold = await fetch(`/api/slots/${slotId}/hold`, {method: 'POST'});
                return {slots: await slots.json(), holdStatus: hold.status};
            }""",
            hao_slot_id,
        )
        assert blocked["slots"] == [], blocked
        assert blocked["holdStatus"] == 404, blocked
        tri.screenshot(path=str(OUT / "connect-gate.png"), full_page=True)
        tri.get_by_role("button", name="Ask to connect with Hao").click()
        expect(gate).to_have_attribute("data-state", "pending")
        expect(gate).to_contain_text("Waiting for Hao Lam to accept")
        print("ok  learner must ask first; server returns 404 on direct hold")

        # 2. Mentor sees the request in an independent browser context and accepts.
        hao.reload()
        request = hao.get_by_test_id("incoming-request").filter(
            has_text="Anh Tri (demo)"
        )
        badge = hao.get_by_test_id("network-badge")
        expect(badge).to_have_text("1")
        expect(request).to_contain_text("Anh Tri (demo)")
        expect(request).to_contain_text("AVL rotations")
        expect(request).to_contain_text("For CS162")
        expect(hao.get_by_text("Sample", exact=True)).to_have_count(0)
        hao.screenshot(path=str(OUT / "connect-mentor-inbox.png"), full_page=True)
        request.get_by_role("button", name="Accept").click()
        expect(hao.get_by_role("status")).to_contain_text("can now see your open times")
        expect(hao.get_by_test_id("connected-learner")).to_contain_text("Anh Tri")
        expect(badge).to_have_count(0)
        hao.screenshot(path=str(OUT / "network-mentor.png"), full_page=True)
        print("ok  mentor accepts from My network; the navbar badge clears")

        # 3. Learner reloads and now sees Hao's open times and the booking form.
        tri.reload()
        expect(tri.get_by_test_id("connect-gate")).to_have_count(0)
        expect(tri.get_by_test_id("slot").first).to_be_visible()
        expect(tri.get_by_role("button", name="Confirm booking")).to_be_visible()
        tri.goto(BASE + "/connections")
        expect(tri.get_by_text("Sample", exact=True)).to_have_count(0)
        expect(
            tri.get_by_test_id("my-request").filter(has_text="Hao Lam (demo)")
        ).to_have_attribute("data-state", "accepted")
        if tri.get_by_test_id("suggested-mentor").count() > 0:
            expect(tri.get_by_test_id("suggested-mentor").first).to_be_visible()
        tri.screenshot(path=str(OUT / "network-learner.png"), full_page=True)
        tri.goto(BASE + "/feed")
        expect(tri.get_by_test_id("feed-network")).to_contain_text("1 connection")
        print("ok  accepted learner sees real times and network counts")

        # 4. A second learner is still gated; decline shows a clear state.
        sign_in(minh, "Minh Tran (demo)", BOOKING)
        minh.get_by_role(
            "button", name=re.compile(r"Ask (to connect with Hao|Hao again)")
        ).click()
        expect(minh.get_by_test_id("connect-gate")).to_have_attribute(
            "data-state", "pending"
        )
        hao.goto(BASE + "/connections")
        hao.get_by_test_id("incoming-request").filter(
            has_text="Minh Tran (demo)"
        ).get_by_role("button", name="Decline").click()
        expect(hao.get_by_role("status")).to_contain_text("Declined Minh Tran (demo).")
        minh.reload()
        expect(minh.get_by_test_id("connect-gate")).to_have_attribute(
            "data-state", "declined"
        )
        expect(minh.get_by_test_id("slot")).to_have_count(0)
        print("ok  declined learner stays gated and can ask again")

        # 5. Mentor removes Anh Tri -> gate closes and server rejects new holds with 404.
        hao.get_by_role("button", name="Remove Anh Tri (demo)").click()
        expect(hao.get_by_role("status")).to_contain_text("can no longer book")
        tri.goto(BASE + BOOKING)
        expect(tri.get_by_test_id("connect-gate")).to_have_attribute(
            "data-state", "none"
        )
        after_remove = tri.evaluate(
            """async (slotId) => (await fetch(`/api/slots/${slotId}/hold`, {method: 'POST'})).status""",
            hao_slot_id,
        )
        assert after_remove == 404, after_remove
        print("ok  removing a connection re-closes the server booking gate")

        # 6. Mobile: no horizontal overflow on the mentor inbox.
        hao.set_viewport_size({"width": 390, "height": 844})
        hao.goto(BASE + "/connections")
        assert hao.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        ), "mobile overflow"
        print("ok  390px mobile")

        assert not errors, errors
        browser.close()
    print("PASS browser_connections")


if __name__ == "__main__":
    main()
