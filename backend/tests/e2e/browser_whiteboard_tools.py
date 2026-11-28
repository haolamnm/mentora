"""Real-browser check for the whiteboard v2 tools and personal viewport.

Run against the isolated rehearsal stack:
    MENTORA_BROWSER_DATABASE_URL=... uv run python backend/tests/e2e/browser_whiteboard_tools.py
"""

import os
from pathlib import Path
from urllib.parse import quote

from connections_seed import accept_connections
from playwright.sync_api import Page, expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
OUT = Path(
    os.getenv(
        "MENTORA_E2E_OUT",
        Path(__file__).resolve().parents[3] / "docs/test/evidence/S4-20",
    )
)
OUT.mkdir(parents=True, exist_ok=True)


def sign_in(page: Page, account: str, path: str):
    page.goto(BASE + "/login?next=" + quote(path, safe=""))
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(lambda url: url.startswith(BASE + path.split("?")[0]))


def drag(page: Page, box: dict, x1: float, y1: float, x2: float, y2: float):
    page.mouse.move(box["x"] + x1, box["y"] + y1)
    page.mouse.down()
    page.mouse.move(box["x"] + x2, box["y"] + y2, steps=8)
    page.mouse.up()


def book_workspace(page: Page) -> str:
    """Use the real booking API so the workspace is never a fixture shortcut."""
    return page.evaluate(
        """async () => {
          const slots = await (await fetch('/api/slots', {cache: 'no-store'})).json();
          const slot = slots.find((item) => item.state === 'available');
          if (!slot) throw new Error('no available slot');
          const held = await fetch(`/api/slots/${slot.id}/hold`, {method: 'POST'});
          if (!held.ok) throw new Error('hold ' + held.status);
          const response = await fetch('/api/bookings', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({slot_id: slot.id, topic: 'Whiteboard tools ' + Date.now()}),
          });
          if (!response.ok) throw new Error('booking ' + response.status);
          return (await response.json()).workspace_id;
        }"""
    )


def main():
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        learner_ctx = browser.new_context(viewport={"width": 1440, "height": 1100})
        accept_connections(learner_ctx, [("learner-tri", "mentor-hao")])
        page = learner_ctx.new_page()
        page.on("pageerror", lambda err: errors.append(str(err)))
        sign_in(page, "Anh Tri (demo)", "/learn")
        workspace = book_workspace(page)
        page.goto(BASE + f"/study-room?workspace={workspace}")

        wb = page.get_by_test_id("whiteboard")
        board = page.get_by_role("application", name="Whiteboard drawing area")
        expect(board).to_be_visible()
        board.scroll_into_view_if_needed()
        box = board.bounding_box()

        wb.get_by_role("button", name="Pen").click()
        drag(page, box, 70, 70, 240, 160)
        wb.get_by_role("button", name="Highlighter").click()
        drag(page, box, 70, 210, 300, 210)
        wb.get_by_role("button", name="Rectangle").click()
        drag(page, box, 330, 80, 500, 190)
        wb.get_by_role("button", name="Arrow").click()
        drag(page, box, 330, 230, 500, 300)

        wb.get_by_role("button", name="Text").click()
        board.scroll_into_view_if_needed()
        box = board.bounding_box()
        page.mouse.click(
            box["x"] + box["width"] * 0.56, box["y"] + box["height"] * 0.16
        )
        editor = page.get_by_label("Text box text")
        editor.fill("AVL rotations")
        editor.press("Control+Enter")

        wb.get_by_role("button", name="Sticky note").click()
        board.scroll_into_view_if_needed()
        box = board.bounding_box()
        page.mouse.click(box["x"] + box["width"] * 0.62, box["y"] + box["height"] * 0.5)
        editor = page.get_by_label("Sticky note text")
        editor.fill("Review heights")
        editor.press("Control+Enter")

        wb.get_by_role("button", name="Select").click()
        sticky = board.locator('[data-element-kind="sticky"]').first
        sticky.click()
        expect(page.get_by_test_id("whiteboard-selection")).to_be_visible()
        sticky_box = sticky.bounding_box()
        page.mouse.move(
            sticky_box["x"] + sticky_box["width"] / 2,
            sticky_box["y"] + sticky_box["height"] / 2,
        )
        page.mouse.down()
        page.mouse.move(
            sticky_box["x"] + sticky_box["width"] / 2 + 35,
            sticky_box["y"] + sticky_box["height"] / 2 + 15,
            steps=5,
        )
        page.mouse.up()

        wb.get_by_role("button", name="Eraser").click()
        sticky_box = sticky.bounding_box()
        page.mouse.click(
            sticky_box["x"] + sticky_box["width"] / 2,
            sticky_box["y"] + sticky_box["height"] / 2,
        )
        expect(sticky).to_have_count(0)
        wb.get_by_role("button", name="Undo").click()
        expect(sticky).to_have_count(1)

        wb.get_by_role("button", name="Zoom in").click()
        expect(page.get_by_test_id("zoom-label")).to_have_text("115%")
        page.get_by_role("button", name="Save", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text("Saved as version 1.")
        page.screenshot(path=str(OUT / "whiteboard-tools.png"), full_page=True)

        saved = page.evaluate(
            """async (id) => (await (await fetch('/api/workspaces/' + id, {cache: 'no-store'})).json()).whiteboard""",
            workspace,
        )
        assert saved["version"] == 2, saved
        kinds = [item["kind"] for item in saved["elements"]]
        assert kinds.count("stroke") == 2, kinds
        assert kinds.count("shape") == 2, kinds
        assert kinds.count("text") == 1, kinds
        assert kinds.count("sticky") == 1, kinds
        assert "zoom" not in saved and "pan" not in saved

        mentor_ctx = browser.new_context(viewport={"width": 1280, "height": 900})
        mentor = mentor_ctx.new_page()
        mentor.on("pageerror", lambda err: errors.append(str(err)))
        sign_in(mentor, "Hao Lam (demo)", f"/study-room?workspace={workspace}")
        expect(mentor.get_by_test_id("zoom-label")).to_have_text("100%")
        expect(mentor.locator('[data-element-kind="sticky"]')).to_have_count(1)

        assert not errors, errors
        browser.close()
    print("PASS browser_whiteboard_tools", OUT)


if __name__ == "__main__":
    main()
