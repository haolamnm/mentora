"""SCRUM-87 real-browser acceptance for the completed-session review screen.

Run only against ``run_learning_rehearsal.py`` (isolated DB, deterministic provider)
with the Next.js production build on :3039. This is UI evidence, not live AI evidence.
"""

from pathlib import Path
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:3039"
OUT = Path("/tmp/mentora-review-evidence")
OUT.mkdir(exist_ok=True)
TOPIC = "Browser review " + str(uuid4())[:8]
COMMENT = "The rotation diagrams made the double-rotation cases easy to follow."


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_context(viewport={"width": 1440, "height": 1050}).new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        page.goto(BASE + "/booking")
        page.get_by_label("Local demo account").select_option("learner-tri")
        page.locator('[data-testid="slot"][data-state="available"]').first.click()
        page.get_by_label("Session topic", exact=True).fill(TOPIC)
        page.get_by_role("button", name="Confirm booking").click()
        expect(page.get_by_role("status")).to_contain_text("Booking confirmed")

        page.get_by_role("link", name="Open learning workspace").last.click()
        page.get_by_role("button", name=TOPIC, exact=False).click()
        page.get_by_label("Shared notes", exact=True).fill(
            "AVL rotations rebalance a search tree after insertion."
        )
        page.get_by_role("button", name="Save notes & board", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text(
            "Notes and whiteboard saved."
        )
        page.get_by_role("button", name="Complete session", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text("Session completed")

        page.get_by_role("link", name="Leave a review").click()
        expect(page).to_have_url(BASE + "/reviews")
        item = page.get_by_test_id("review-item").filter(has_text=TOPIC)
        expect(item).to_be_visible()
        expect(item).to_contain_text("Completed · one review")

        page.get_by_test_id("rating-clarity_rating-5").click()
        page.get_by_test_id("rating-patience_rating-4").click()
        page.get_by_test_id("rating-punctuality_rating-3").click()
        page.get_by_test_id("review-comment").fill(COMMENT)
        page.screenshot(path=str(OUT / "review-form.png"), full_page=True)
        before = page.evaluate(
            "fetch('/api/mentors/mentor-hao/reputation',{credentials:'same-origin'})"
            ".then(r=>r.json()).then(d=>d.review_count)"
        )
        page.get_by_role("button", name="Submit review").click()

        expect(page.get_by_role("status").first).to_contain_text("Review saved")
        expect(page.get_by_test_id("reviews-empty")).to_be_visible()
        panel = page.get_by_test_id("reputation-panel")
        expect(panel).to_contain_text(f"{before + 1} review")
        expect(panel).to_contain_text("4.00")
        expect(panel).to_contain_text("not a verified measure")
        page.screenshot(path=str(OUT / "review-saved.png"), full_page=True)

        page.reload()
        expect(page.get_by_test_id("reviews-empty")).to_be_visible()
        expect(page.get_by_test_id("reputation-panel")).to_contain_text("4.00")
        expect(page.get_by_test_id("reputation-panel")).to_contain_text(
            f"{before + 1} review"
        )

        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path=str(OUT / "review-mobile.png"), full_page=True)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")

        page.goto(BASE + "/learn")
        page.get_by_label("Local demo account").select_option("mentor-hao")
        expect(page.get_by_text("Signed in as", exact=False)).to_contain_text("Hao Lam")
        page.goto(BASE + "/reviews")
        expect(page.get_by_test_id("reviews-unavailable")).to_contain_text(
            "Reviews are written by learners"
        )

        page.goto(BASE + "/learn")
        page.get_by_label("Local demo account").select_option("learner-minh")
        expect(page.get_by_text("Signed in as", exact=False)).to_contain_text(
            "Minh Tran"
        )
        page.goto(BASE + "/reviews")
        expect(page.get_by_test_id("reviews-empty")).to_be_visible()
        expect(page.get_by_test_id("review-item")).to_have_count(0)

        assert not errors, errors
        browser.close()
    print(
        "PASS: learner completes a session, submits 5/4/3 with a comment once, "
        "sees the real 4.00 aggregate and empty state, survives reload, and "
        "mentor/outsider accounts cannot review."
    )


if __name__ == "__main__":
    main()
