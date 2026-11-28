"""Two-account real-browser rehearsal of the study room and wrap-up (S4-23, S4-24).

Run only against run_learning_rehearsal.py (isolated DB, test-only provider; never a
production mode), plus the production web server on :3039:

    MENTORA_BROWSER_DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4_browser_test \\
        backend/.venv/bin/python backend/tests/e2e/run_learning_rehearsal.py
    uv run --project backend python backend/tests/e2e/browser_learning.py

The deterministic provider is not real Gemini evidence.
"""

import os
import re
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from connections_seed import accept_connections
from playwright.sync_api import BrowserContext, Page, expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
OUT = Path(
    os.getenv(
        "MENTORA_E2E_OUT",
        Path(__file__).resolve().parents[3] / "docs/pa4-implementation/screenshots",
    )
)
OUT.mkdir(parents=True, exist_ok=True)
TOPIC = "Browser learning " + str(uuid4())[:8]
NOTES = """# AVL rotations
- Balance factor = height(left) - height(right)
- Rotations rewire pointers in $O(1)$

```cpp
Node* rotateRight(Node* y);
```"""
POLL_WAIT = 20_000  # the room checks every 8 s


def signed_in(context: BrowserContext, account: str, path: str, errors: list) -> Page:
    page = context.new_page()
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(BASE + "/login?next=" + quote(path, safe=""))
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(lambda url: url.startswith(BASE + path.split("?")[0]))
    return page


def draw(page: Page):
    board = page.get_by_role("application", name="Whiteboard drawing area")
    board.scroll_into_view_if_needed()
    box = board.bounding_box()
    page.mouse.move(box["x"] + 30, box["y"] + 30)
    page.mouse.down()
    page.mouse.move(box["x"] + 120, box["y"] + 110, steps=6)
    page.mouse.up()


def main():
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        learner_ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        accept_connections(learner_ctx, [("learner-tri", "mentor-hao")])
        mentor_ctx = browser.new_context(viewport={"width": 1280, "height": 1000})
        outsider_ctx = browser.new_context(viewport={"width": 1280, "height": 900})

        # 1. Book, then open the session's own room from the confirmation.
        tri = signed_in(
            learner_ctx, "Anh Tri (demo)", "/booking?mentor=mentor-hao", errors
        )
        tri.locator('[data-testid="slot"][data-state="available"]').first.click()
        tri.get_by_label("Session topic", exact=True).fill(TOPIC)
        tri.get_by_role("button", name="Confirm booking").click()
        tri.get_by_test_id("booking-done").get_by_role(
            "link", name="Open the study room"
        ).click()
        expect(tri).to_have_url(re.compile(r"/study-room\?workspace=.+"))
        wid = tri.url.split("workspace=")[1]
        expect(tri.get_by_role("heading", name=TOPIC)).to_be_visible()
        expect(tri.get_by_text("with Hao Lam (demo) (mentor)")).to_be_visible()
        expect(tri.get_by_test_id("save-state")).to_have_text("Nothing saved yet")
        print("ok  booking opens its own study room")

        # 2. Notes + board save together as a version; preview renders the Markdown.
        notes = tri.get_by_label("Shared notes", exact=True)
        notes.fill(NOTES)
        draw(tri)
        expect(tri.get_by_test_id("save-state")).to_have_text("Unsaved changes")
        tri.get_by_role("button", name="Save", exact=True).click()
        expect(tri.get_by_role("status")).to_have_text("Saved as version 1.")
        tri.get_by_role("tab", name="Preview").click()
        preview = tri.get_by_test_id("notes-preview")
        expect(preview.get_by_role("heading", name="AVL rotations")).to_be_visible()
        expect(preview.locator("pre code")).to_contain_text("rotateRight")
        tri.screenshot(path=str(OUT / "study-room.png"), full_page=True)
        tri.get_by_role("tab", name="Write").click()
        print("ok  notes and whiteboard saved as v1; preview renders code and headings")

        # 3. The mentor opens the same room from "Your sessions" and saves.
        hao = signed_in(mentor_ctx, "Hao Lam (demo)", "/learn", errors)
        session = hao.get_by_test_id("session").filter(has_text=TOPIC)
        session.get_by_role(
            "link", name=re.compile("Enter study room|Open notes")
        ).click()
        expect(hao.get_by_label("Shared notes", exact=True)).to_have_value(NOTES)
        expect(
            hao.get_by_role("application", name="Whiteboard drawing area").locator(
                '[data-element-kind="stroke"]'
            )
        ).to_have_count(1)
        hao.get_by_label("Shared notes", exact=True).fill(
            NOTES + "\n- Mentor: check heights"
        )
        hao.get_by_role("button", name="Save", exact=True).click()
        expect(hao.get_by_role("status")).to_have_text("Saved as version 2.")
        # The learner had nothing unsaved, so polling loads v2 by itself.
        expect(tri.get_by_role("status")).to_contain_text("(v2)", timeout=POLL_WAIT)
        expect(notes).to_have_value(NOTES + "\n- Mentor: check heights")
        print("ok  partner's save arrives by polling when you have no draft")

        # 4. Both edit: the learner is told about v3, saving shows the conflict choice.
        notes.fill(NOTES + "\n- Learner draft")
        hao.get_by_label("Shared notes", exact=True).fill(NOTES + "\n- Mentor v3")
        hao.get_by_role("button", name="Save", exact=True).click()
        expect(hao.get_by_role("status")).to_have_text("Saved as version 3.")
        expect(tri.get_by_test_id("newer-version")).to_be_visible(timeout=POLL_WAIT)
        expect(notes).to_have_value(NOTES + "\n- Learner draft")
        tri.get_by_role("button", name="Save", exact=True).click()
        conflict = tri.get_by_test_id("save-conflict")
        expect(conflict).to_contain_text("Version 3 was saved while you were editing")
        tri.screenshot(path=str(OUT / "study-room-conflict.png"), full_page=True)
        conflict.get_by_role("button", name="Save mine as v4").click()
        expect(tri.get_by_role("status")).to_have_text("Saved as version 4.")
        print("ok  stale save keeps the draft and resolves as the next version")

        # 5. End the session: read-only room, wrap-up page.
        tri.get_by_role("button", name="End session").click()
        tri.get_by_test_id("confirm-complete").get_by_role(
            "button", name="End session"
        ).click()
        expect(tri).to_have_url(re.compile(r"/post-session\?workspace=.+"))
        expect(tri.get_by_test_id("wrap-state")).to_contain_text("Completed")
        expect(tri.get_by_text("Version 4", exact=True)).to_be_visible()
        print("ok  end session goes to the wrap-up with the final version")

        # 6. Both agree, then generate; suggestions persist after refresh.
        generate = tri.get_by_role("button", name="Generate revision")
        tri.get_by_label("I agree to send the saved notes to Meowtor").check()
        expect(tri.get_by_test_id("consents")).to_contain_text("You agreed")
        expect(generate).to_be_disabled()
        hao.goto(BASE + "/post-session?workspace=" + wid)
        hao.get_by_label("I agree to send the saved notes to Meowtor").check()
        expect(hao.get_by_role("status")).to_contain_text("You agreed")
        tri.reload()
        expect(tri.get_by_test_id("consents")).to_contain_text("Hao Lam (demo) agreed")
        tri.get_by_role("button", name="Generate revision").click()
        revision = tri.get_by_test_id("revision")
        expect(revision).to_contain_text("From saved notes v4")
        expect(revision).to_contain_text("test-only / deterministic-fixture")
        card = tri.get_by_test_id("flashcard")
        card.click()
        expect(card).to_contain_text("Answer")
        tri.reload()
        expect(tri.get_by_test_id("revision")).to_be_visible()
        tri.screenshot(path=str(OUT / "post-session-wrap-up.png"), full_page=True)
        print("ok  two-party consent, generation, flashcards, refresh persistence")

        # 7. The completed room is read-only.
        tri.goto(BASE + "/study-room?workspace=" + wid)
        expect(tri.get_by_test_id("save-state")).to_have_text("Completed")
        expect(tri.get_by_label("Shared notes", exact=True)).to_have_count(0)
        expect(tri.get_by_role("link", name="Open wrap-up").first).to_be_visible()
        print("ok  completed room is read-only")

        # 8. An outsider cannot open the room or the wrap-up, even with the URL.
        minh = signed_in(outsider_ctx, "Minh Tran (demo)", "/learn", errors)
        for path in ("/study-room", "/post-session"):
            minh.goto(BASE + f"{path}?workspace={wid}")
            expect(minh.get_by_test_id("room-error")).to_contain_text(
                "Workspace not found."
            )
        print("ok  outsider gets 'not found'")

        # 9. Mobile: no horizontal overflow.
        for page, path in (
            (tri, "/study-room"),
            (tri, "/post-session"),
            (tri, "/learn"),
        ):
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(BASE + (f"{path}?workspace={wid}" if path != "/learn" else path))
            page.wait_for_load_state("networkidle")
            assert page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            ), f"mobile overflow on {path}"
        tri.goto(BASE + "/learn")
        tri.screenshot(path=str(OUT / "study-sessions-mobile.png"), full_page=True)
        print("ok  390px mobile")

        assert not errors, errors
        browser.close()
    print("PASS browser_learning")


if __name__ == "__main__":
    main()
