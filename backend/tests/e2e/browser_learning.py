"""Two-account real-browser rehearsal; run only against run_learning_rehearsal.py.

The deterministic provider is supplied by that isolated test server, never by a
production environment flag. This check is not real Gemini evidence.
"""

from pathlib import Path
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:3039"
OUT = Path("/tmp/mentora-learning-evidence")
OUT.mkdir(exist_ok=True)
TOPIC = "Browser learning " + str(uuid4())[:8]
NOTES = "An AVL tree maintains heights. Balance factor is left height minus right height. Rotations rewire pointers in constant time."


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        learner = browser.new_context(viewport={"width": 1440, "height": 1050})
        mentor = browser.new_context(viewport={"width": 1280, "height": 1000})
        page = learner.new_page()
        other = mentor.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        other.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(BASE + "/learn")
        page.get_by_label("Local demo account", exact=True).select_option("learner-tri")
        expect(page.get_by_text("Signed in as", exact=False)).to_contain_text("Anh Tri")
        page.get_by_label("Course", exact=True).fill("CS162")
        page.get_by_label("Your learning goal").fill("AVL rotations")
        page.get_by_role("button", name="Find mentors").click()
        expect(
            page.get_by_role("heading", name="Hao Lam (demo)", exact=True)
        ).to_be_visible()
        page.get_by_role("link", name="Choose a time with Hao Lam (demo)").click()
        expect(page).to_have_url(BASE + "/booking?mentor=mentor-hao")
        page.locator('[data-testid="slot"][data-state="available"]').first.click()
        page.get_by_label("Session topic", exact=True).fill(TOPIC)
        page.get_by_role("button", name="Confirm booking").click()
        expect(page.get_by_role("status")).to_contain_text("Booking confirmed")
        page.get_by_role("link", name="Open learning workspace").last.click()
        page.get_by_role("button", name=TOPIC, exact=False).click()
        notes = page.get_by_label("Shared notes", exact=True)
        notes.fill(NOTES)
        board = page.get_by_role("img", name="Whiteboard drawing area").bounding_box()
        page.mouse.move(board["x"] + 20, board["y"] + 20)
        page.mouse.down()
        page.mouse.move(board["x"] + 90, board["y"] + 100, steps=5)
        page.mouse.up()
        page.get_by_role("button", name="Save notes & board", exact=True).click()
        expect(page.get_by_role("status")).to_have_text("Notes and whiteboard saved.")
        wid = page.url.split("workspace=")[1]
        expect(
            page.get_by_role("img", name="Whiteboard drawing area").locator("polyline")
        ).to_have_count(2)

        other.goto(BASE + "/learn")
        other.get_by_label("Local demo account", exact=True).select_option("mentor-hao")
        other.get_by_role("button", name=TOPIC, exact=False).click()
        expect(other.get_by_label("Shared notes", exact=True)).to_have_value(NOTES)
        other.get_by_label("Shared notes", exact=True).fill(
            NOTES + " The mentor saved this update."
        )
        other.get_by_role("button", name="Save notes & board", exact=True).click()
        expect(other.get_by_role("status")).to_have_text("Notes and whiteboard saved.")
        notes.fill(NOTES + " Unsaved learner draft.")
        page.get_by_role("button", name="Save notes & board", exact=True).click()
        expect(page.locator("p[role=alert]")).to_contain_text("Notes changed")
        expect(notes).to_have_value(NOTES + " Unsaved learner draft.")
        page.once("dialog", lambda dialog: dialog.accept())
        page.get_by_role("button", name="Refresh saved workspace").click()
        expect(notes).to_have_value(NOTES + " The mentor saved this update.")

        consent = "I consent to sending the saved notes for revision generation."
        other.get_by_label(consent).check()
        expect(other.get_by_role("status")).to_have_text("Your AI consent is saved.")
        page.get_by_label(consent).check()
        expect(page.get_by_role("status")).to_have_text("Your AI consent is saved.")
        page.get_by_role("button", name="Complete session", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text("Session completed")
        page.get_by_role("button", name="Generate revision", exact=True).click()
        expect(page.get_by_role("heading", name="Revision suggestions")).to_be_visible()
        for heading in (
            "Concept summary",
            "Three-day plan",
            "Check your understanding",
            "Flashcards",
        ):
            expect(page.get_by_role("heading", name=heading)).to_be_visible()
        expect(page.get_by_text("not a verified measure of mastery")).to_be_visible()
        expect(page.get_by_text("source SHA-256", exact=False)).to_be_visible()
        expect(page.locator("details")).to_have_count(6)
        expect(
            page.get_by_text("Notes v2 · test-only / deterministic-fixture")
        ).to_be_visible()

        page.get_by_role("button", name="Generate another revision").click()
        expect(page.get_by_role("heading", name="Revision suggestions")).to_have_count(
            2
        )
        page.reload()
        expect(page.get_by_role("heading", name="Revision suggestions")).to_have_count(
            2
        )
        expect(
            page.get_by_text("Notes v2 · test-only / deterministic-fixture")
        ).to_have_count(2)
        expect(
            page.get_by_role("img", name="Whiteboard drawing area").locator("polyline")
        ).to_have_count(2)
        page.screenshot(path=str(OUT / "desktop.png"), full_page=True)
        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path=str(OUT / "mobile.png"), full_page=True)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")

        # Outsider cannot recover the workspace even with its exact URL.
        page.get_by_label("Local demo account", exact=True).select_option(
            "learner-minh"
        )
        expect(page.get_by_text("Signed in as", exact=False)).to_contain_text(
            "Minh Tran"
        )
        expect(page.get_by_role("heading", name=TOPIC, exact=True)).to_have_count(0)
        page.goto(BASE + "/learn?workspace=" + wid)
        expect(page.locator("p[role=alert]")).to_have_text("Workspace not found.")
        expect(page.get_by_label("Shared notes", exact=True)).to_have_count(0)
        assert not errors, errors
        browser.close()
    print(
        "PASS: real search → hold/confirm → shared notes/board → stale-save recovery → two-party consent → completion → two test-provider revisions with all components/source labels → refresh persistence; outsider denied; desktop/mobile no JS errors."
    )


if __name__ == "__main__":
    main()
