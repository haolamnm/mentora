"""Real-browser check of the administrator area (S4-34, SCRUM-86) and progress (S4-33, SCRUM-85).

Covers what browser_resources_admin.py does not:
- one section switcher (AdminNav) across /admin and /admin/resources, with the current
  section marked, keyboard navigation and the browser Back button;
- one credential queue: a pending claim is decided on /admin and never duplicated on
  /admin/resources; the decision persists and the pending count drops;
- learners and mentors see no admin data in the page, and the API refuses them;
- role navigation in the app navbar for learner, mentor and admin;
- progress shows the server's real aggregates (or its empty state) for a learner;
- 390 px without horizontal overflow on every admin screen.

Needs API :8039 (MENTORA_DEMO_AUTH=1) and the production web server :3039 on a
disposable database (run_learning_rehearsal.py), never ``mentora_s4``:

    uv run --project backend python backend/tests/e2e/browser_admin_sections.py
"""

import os
import re
from uuid import uuid4

from playwright.sync_api import Browser, expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
DB = os.getenv("MENTORA_E2E_DATABASE_URL", "")
assert not DB.rstrip("/").endswith("/mentora_s4"), "Use a disposable database."
EVIDENCE = "E2E admin sections transcript " + str(uuid4())[:8]
NAV = "Administration sections"


def session(browser: Browser, user_id: str, width: int = 1280):
    context = browser.new_context(viewport={"width": width, "height": 900})
    login = context.request.post(BASE + "/api/demo/login", data={"user_id": user_id})
    assert login.status == 200, f"login {user_id}: {login.status}"
    page = context.new_page()
    return context, page


def main():
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        admin_ctx, admin = session(browser, "admin-demo")
        mentor_ctx, mentor = session(browser, "mentor-hao")
        learner_ctx, learner = session(browser, "learner-minh")
        for page in (admin, mentor, learner):
            page.on("pageerror", lambda err: errors.append(str(err)))

        # 1. A mentor sends evidence through the API (the form is covered elsewhere).
        sent = mentor_ctx.request.post(
            BASE + "/api/mentors/me/credentials",
            data={"kind": "degree", "evidence": EVIDENCE},
        )
        assert sent.status in (200, 201), sent.status
        pending = admin_ctx.request.get(BASE + "/api/admin/credentials?status=pending")
        assert pending.ok, pending.status
        total = pending.json()["total"]
        assert total >= 1, total
        print("ok  a pending claim exists for the admin to decide")

        # 2. /admin: the shared header, Credentials marked current, the claim is listed once.
        admin.goto(BASE + "/admin")
        nav = admin.get_by_role("navigation", name=NAV)
        expect(nav.get_by_role("link")).to_have_count(3)
        current = nav.locator("[aria-current=page]")
        expect(current).to_have_text(f"Credentials ({total})")
        expect(admin.get_by_role("heading", level=1)).to_have_text("Administration")
        row = admin.locator("[data-testid=admin-item]").filter(has_text=EVIDENCE)
        expect(row).to_have_count(1)
        print("ok  /admin shows the section switcher and the claim once")

        # 3. Reports & resources has no second credential queue.
        nav.get_by_role("link", name=re.compile(r"^Reports & resources")).click()
        expect(admin).to_have_url(BASE + "/admin/resources?tab=reports")
        nav = admin.get_by_role("navigation", name=NAV)
        expect(nav.locator("[aria-current=page]")).to_contain_text(
            "Reports & resources"
        )
        expect(admin.get_by_role("heading", name="Open reports")).to_be_visible()
        expect(admin.get_by_text(EVIDENCE)).to_have_count(0)
        expect(admin.locator("[data-testid=credential-row]")).to_have_count(0)
        print("ok  /admin/resources has no duplicate credential queue")

        # 4. Keyboard: focus the Catalogue link and press Enter.
        catalogue = nav.get_by_role("link", name=re.compile(r"^Catalogue"))
        catalogue.focus()
        expect(catalogue).to_be_focused()
        admin.keyboard.press("Enter")
        expect(admin).to_have_url(BASE + "/admin/resources?tab=catalogue")
        expect(
            admin.get_by_role("navigation", name=NAV).locator("[aria-current=page]")
        ).to_contain_text("Catalogue")
        expect(admin.get_by_text("Open reports")).to_have_count(0)
        print("ok  keyboard reaches and opens a section")

        # 5. Back returns to the previous section, then to Credentials.
        admin.go_back()
        expect(admin).to_have_url(BASE + "/admin/resources?tab=reports")
        expect(admin.get_by_role("heading", name="Open reports")).to_be_visible()
        admin.go_back()
        expect(admin).to_have_url(BASE + "/admin")
        print("ok  Back moves between sections")

        # 6. Decide the claim: it leaves the pending queue, the count drops, it persists.
        row = admin.locator("[data-testid=admin-item]").filter(has_text=EVIDENCE)
        row.locator("[data-testid=decision-reason]").fill(
            "E2E: evidence is a test string, not a transcript."
        )
        row.locator("[data-testid=decision-reject]").click()
        expect(
            admin.locator("[data-testid=admin-item]").filter(has_text=EVIDENCE)
        ).to_have_count(0)
        expect(
            admin.get_by_role("navigation", name=NAV).locator("[aria-current=page]")
        ).to_have_text(f"Credentials ({total - 1})")
        admin.reload()
        expect(admin.get_by_text(EVIDENCE)).to_have_count(0)
        admin.get_by_role("button", name="Rejected").click()
        expect(
            admin.locator("[data-testid=admin-item]").filter(has_text=EVIDENCE)
        ).to_have_count(1)
        mine = mentor_ctx.request.get(BASE + "/api/mentors/me/credentials").json()
        states = [c["status"] for c in mine["items"] if c["evidence"] == EVIDENCE]
        assert states == ["rejected"], states
        print("ok  the decision persists; pending count drops; it shows under Rejected")

        # 7. Learner and mentor: no admin data on either page; the API refuses them.
        for who, page, ctx in (
            ("learner", learner, learner_ctx),
            ("mentor", mentor, mentor_ctx),
        ):
            page.goto(BASE + "/admin")
            expect(page.get_by_test_id("admin-unavailable")).to_be_visible()
            expect(page.get_by_role("navigation", name=NAV)).to_have_count(0)
            expect(page.locator("[data-testid=admin-item]")).to_have_count(0)
            page.goto(BASE + "/admin/resources?tab=catalogue")
            expect(
                page.get_by_role("heading", name="Administrator only")
            ).to_be_visible()
            expect(page.get_by_role("navigation", name=NAV)).to_have_count(0)
            expect(page.locator("[data-testid=report-row]")).to_have_count(0)
            for path in (
                "/api/admin/credentials?status=pending",
                "/api/resources/admin/reports",
            ):
                status = ctx.request.get(BASE + path).status
                assert status in (403, 404), (who, path, status)
            decided = ctx.request.post(
                BASE
                + "/api/admin/credentials/00000000-0000-0000-0000-000000000000/decision",
                data={"outcome": "approved", "reason": "not an admin"},
            ).status
            assert decided in (403, 404, 422), (who, decided)
        print("ok  learners and mentors see no admin data; the API refuses them")

        # 8. Navbar: each role sees its own links, and only the admin sees Admin.
        expected = {
            "admin": (admin, ["Admin", "Find a mentor", "Resources"]),
            "mentor": (mentor, ["Feed", "Network", "Sessions", "Open times"]),
            "learner": (learner, ["Feed", "Find a mentor", "Network", "Sessions"]),
        }
        for who, (page, links) in expected.items():
            page.goto(BASE + "/resources")
            main_nav = page.get_by_role("navigation", name="Main navigation")
            for label in links:
                expect(
                    main_nav.get_by_role("link", name=label, exact=True)
                ).to_be_visible()
            admin_links = main_nav.get_by_role("link", name="Admin", exact=True)
            expect(admin_links).to_have_count(1 if who == "admin" else 0)
        admin.goto(BASE + "/admin/resources?tab=reports")
        expect(
            admin.get_by_role("navigation", name="Main navigation").get_by_role(
                "link", name="Admin", exact=True
            )
        ).to_have_attribute("aria-current", "page")
        print("ok  navbar links match each role; Admin stays current on sub-pages")

        # 9. Progress for a learner shows the server's own numbers, or its empty state.
        summary = learner_ctx.request.get(BASE + "/api/progress").json()
        learner.goto(BASE + "/progress")
        if summary["completed_sessions"] == 0:
            empty = learner.get_by_test_id("progress-empty")
            expect(empty).to_be_visible()
            expect(empty.get_by_role("link")).to_have_count(1)
        expect(learner.get_by_test_id("stat-revisions")).to_have_text(
            str(summary["revision_assets"])
        )
        if summary["topics"]:
            expect(learner.get_by_test_id("topics").locator("li")).to_have_count(
                len(summary["topics"])
            )
        learner.goto(BASE + "/reviews")
        expect(
            learner.get_by_test_id("no-reviews").or_(
                learner.get_by_test_id("review-item").first
            )
        ).to_be_visible()
        print(
            "ok  progress matches /api/progress"
            + (
                " and shows the empty state"
                if summary["completed_sessions"] == 0
                else ""
            )
        )

        # 10. 390 px: every admin screen fits.
        small_ctx, small = session(browser, "admin-demo", width=390)
        small.on("pageerror", lambda err: errors.append(str(err)))
        for path in (
            "/admin",
            "/admin/resources?tab=reports",
            "/admin/resources?tab=catalogue",
        ):
            small.goto(BASE + path)
            expect(small.get_by_role("navigation", name=NAV)).to_be_visible()
            width = small.evaluate("document.documentElement.scrollWidth")
            assert width <= 390, f"{path}: horizontal overflow {width}px"
        print("ok  390px admin screens without horizontal overflow")

        assert not errors, errors
        browser.close()
    print("PASS browser_admin_sections")


if __name__ == "__main__":
    main()
