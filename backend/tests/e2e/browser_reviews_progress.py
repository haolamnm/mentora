"""Real-browser check for S4-33 (SCRUM-85): session review and study progress screens.

Run against run_learning_rehearsal.py (isolated DB, test-only provider) and the
production web server on :3039:

    MENTORA_BROWSER_DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4_browser_test \\
        backend/.venv/bin/python backend/tests/e2e/run_learning_rehearsal.py
    uv run --project backend python backend/tests/e2e/browser_reviews_progress.py

Everything goes through the real reviews/progress API. The only injected response is
one failed GET /api/progress, to prove the retry path.
"""

import os
import re
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from connections_seed import accept_connections
from playwright.sync_api import Browser, Page, expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
OUT = Path(
    os.getenv(
        "MENTORA_E2E_OUT",
        Path(__file__).resolve().parents[3] / "docs/pa4-implementation/screenshots",
    )
)
OUT.mkdir(parents=True, exist_ok=True)
TOPIC = "Review check " + str(uuid4())[:8]


def signed_in(browser: Browser, account: str, path: str, errors: list) -> Page:
    context = browser.new_context(viewport={"width": 1280, "height": 1000})
    accept_connections(context, [("learner-tri", "mentor-hao")])
    page = context.new_page()
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(BASE + "/login?next=" + quote(path, safe=""))
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(lambda url: url.startswith(BASE + path.split("?")[0]))
    return page


def rate(page: Page, clarity: int, patience: int, punctuality: int):
    for label, value in (
        ("Clarity", clarity),
        ("Patience", patience),
        ("Punctuality", punctuality),
    ):
        page.get_by_label(f"{label} {value} of 5").check()


def main():
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()

        # 1. Finish a session: book, save notes, end it in the study room.
        tri = signed_in(browser, "Anh Tri (demo)", "/booking?mentor=mentor-hao", errors)
        tri.locator('[data-testid="slot"][data-state="available"]').first.click()
        tri.get_by_label("Session topic", exact=True).fill(TOPIC)
        tri.get_by_role("button", name="Confirm booking").click()
        tri.get_by_test_id("booking-done").get_by_role(
            "link", name="Open the study room"
        ).click()
        expect(tri).to_have_url(re.compile(r"/study-room\?workspace=.+"))
        tri.get_by_label("Shared notes", exact=True).fill("# Heaps\n- sift down")
        tri.get_by_role("button", name="Save", exact=True).click()
        expect(tri.get_by_role("status")).to_have_text("Saved as version 1.")
        tri.get_by_role("button", name="End session").click()
        tri.get_by_test_id("confirm-complete").get_by_role(
            "button", name="End session"
        ).click()
        expect(tri).to_have_url(re.compile(r"/post-session\?workspace=.+"))
        print("ok  session ended in the study room")

        # 2. The wrap-up links to the review for this exact session.
        tri.get_by_test_id("rate-session").get_by_role(
            "link", name="Rate this session"
        ).click()
        expect(tri).to_have_url(re.compile(r"/reviews\?booking=.+"))
        booking = tri.url.split("booking=")[1]
        item = tri.get_by_test_id("review-item").filter(has_text=TOPIC)
        expect(item).to_have_attribute("data-focus", "true")
        expect(tri.get_by_test_id("review-item").first).to_contain_text(TOPIC)
        submit = item.get_by_role("button", name="Submit review")
        expect(submit).to_be_disabled()
        print("ok  wrap-up opens the focused review; submit waits for all ratings")

        # 3. A second tab has the same form open: it will hit the one-review rule.
        twin = tri.context.new_page()
        twin.on("pageerror", lambda err: errors.append(str(err)))
        twin.goto(BASE + "/reviews?booking=" + booking)
        twin_item = twin.get_by_test_id("review-item").filter(has_text=TOPIC)
        expect(twin_item).to_be_visible()

        rate(item, 5, 4, 3)
        item.get_by_label("Review comment").fill("Clear steps, good pace.")
        expect(submit).to_be_enabled()
        tri.screenshot(path=str(OUT / "review-form.png"), full_page=True)
        submit.click()
        done = tri.get_by_test_id("review-done")
        expect(done).to_contain_text("clarity 5, patience 4, punctuality 3")
        expect(tri.get_by_test_id("review-item").filter(has_text=TOPIC)).to_have_count(
            0
        )
        print("ok  review persists with three separate ratings")

        rate(twin_item, 2, 2, 2)
        twin_item.get_by_role("button", name="Submit review").click()
        expect(twin.get_by_test_id("review-done")).to_contain_text(
            "already has a review"
        )
        twin.close()
        print("ok  duplicate review is refused by the server and explained")

        # 4. After refresh the session is no longer eligible.
        tri.reload()
        expect(tri.get_by_test_id("not-eligible")).to_be_visible()
        expect(tri.get_by_test_id("review-item").filter(has_text=TOPIC)).to_have_count(
            0
        )
        print("ok  refresh shows the session can't be reviewed again")

        # 5. Learner progress: real aggregates, topic and history.
        tri.goto(BASE + "/progress")
        stats = tri.get_by_test_id("progress-stats")
        expect(stats).to_be_visible()
        assert int(tri.get_by_test_id("stat-sessions").inner_text()) >= 1
        expect(tri.get_by_test_id("topics")).to_contain_text(TOPIC)
        expect(tri.get_by_test_id("history")).to_contain_text(TOPIC)
        # The reviewed session is not waiting for a review (the list may be absent).
        expect(
            tri.get_by_test_id("to-review").locator("li").filter(has_text=TOPIC)
        ).to_have_count(0)
        tri.screenshot(path=str(OUT / "progress-learner.png"), full_page=True)
        print("ok  learner progress counts the completed session and its topic")

        # 6. A failed load shows a retry that recovers.
        failed = {"done": False}

        def fail_once(route):
            if failed["done"]:
                route.continue_()
                return
            failed["done"] = True
            route.fulfill(
                status=503,
                content_type="application/json",
                body='{"detail":{"code":"unavailable","message":"Progress is unavailable right now."}}',
            )

        tri.route("**/api/progress", fail_once)
        tri.reload()
        error = tri.get_by_test_id("progress-error")
        expect(error).to_contain_text("Progress is unavailable right now.")
        error.get_by_role("button", name="Try again").click()
        expect(tri.get_by_test_id("progress-stats")).to_be_visible()
        tri.unroute("**/api/progress")
        print("ok  progress load failure recovers with Try again")

        # 7. Mentor: review averages on progress; the review page is learner-only.
        hao = signed_in(browser, "Hao Lam (demo)", "/progress", errors)
        reputation = hao.get_by_test_id("reputation")
        expect(reputation).to_contain_text("review")
        expect(
            reputation.get_by_role("img", name=re.compile("Clarity"))
        ).to_be_visible()
        hao.screenshot(path=str(OUT / "progress-mentor.png"), full_page=True)
        hao.goto(BASE + "/reviews")
        expect(hao.get_by_test_id("reviews-learner-only")).to_be_visible()
        print("ok  mentor sees review averages; review form is learner-only")

        # 8. 390px: no horizontal overflow.
        for page, path in ((tri, "/reviews"), (tri, "/progress"), (hao, "/progress")):
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(BASE + path)
            page.wait_for_load_state("networkidle")
            assert page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            ), f"mobile overflow on {path}"
        print("ok  390px mobile")

        assert not errors, errors
        browser.close()
    print("PASS browser_reviews_progress")


if __name__ == "__main__":
    main()
