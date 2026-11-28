"""Two-account real-browser check of the focus room (Tri's review, 17 Nov).

The room hides the app navbar, panes expand, each person sees where the other is
looking, and "Follow" makes the learner's view track the mentor's. Locally there is no
Supabase Realtime, so the room uses its BroadcastChannel fallback; this test relays
those messages between the two browser contexts, standing in for the realtime server.

    MENTORA_BROWSER_DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4_browser_test \\
        backend/.venv/bin/python backend/tests/e2e/run_learning_rehearsal.py
    uv run --project backend python backend/tests/e2e/browser_focus_room.py
"""

import os
import re
import time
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
TOPIC = "Focus room " + str(uuid4())[:8]

# Copy every focus-room BroadcastChannel message to a queue the test can relay.
RELAY_SCRIPT = """
(() => {
  const original = BroadcastChannel.prototype.postMessage;
  window.__relayOut = [];
  window.__deliver = (name, data) => {
    const channel = new BroadcastChannel(name);
    original.call(channel, data);
    channel.close();
  };
  BroadcastChannel.prototype.postMessage = function (data) {
    original.call(this, data);
    if (this.name.startsWith("mentora:focus:")) window.__relayOut.push([this.name, data]);
  };
})();
"""


class Relay:
    """Stands in for the realtime server between two browser contexts."""

    def __init__(self, *pages: Page):
        self.pages = pages

    def pump(self):
        for source in self.pages:
            messages = source.evaluate("() => window.__relayOut.splice(0)")
            for target in self.pages:
                if target is source:
                    continue
                for name, data in messages:
                    target.evaluate("([n, d]) => window.__deliver(n, d)", [name, data])

    def until(self, check, timeout: float = 10.0):
        end = time.time() + timeout
        while True:
            self.pump()
            try:
                check()
                return
            except AssertionError:
                if time.time() > end:
                    raise
            time.sleep(0.2)


def signed_in(context: BrowserContext, account: str, path: str, errors: list) -> Page:
    page = context.new_page()
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(BASE + "/login?next=" + quote(path, safe=""))
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(lambda url: url.startswith(BASE + path.split("?")[0]))
    return page


def quick(locator, text):
    expect(locator).to_have_text(text, timeout=600)


def main():
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        learner_ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        mentor_ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        for ctx in (learner_ctx, mentor_ctx):
            ctx.add_init_script(RELAY_SCRIPT)
        accept_connections(learner_ctx, [("learner-tri", "mentor-hao")])

        # 1. Book a session and open its room: no app navbar, partner not here yet.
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
        expect(tri.get_by_label("Shared notes", exact=True)).to_be_visible()
        expect(tri.get_by_role("navigation", name="Main navigation")).to_have_count(0)
        expect(tri.get_by_test_id("partner-where")).to_have_text(
            "Hao hasn’t opened the room yet"
        )
        print("ok  the room is its own space; the partner is shown as not here yet")

        # 2. The mentor joins: each sees the other.
        hao = signed_in(mentor_ctx, "Hao Lam (demo)", "/learn", errors)
        hao.get_by_test_id("session").filter(has_text=TOPIC).get_by_role(
            "link", name=re.compile("Enter study room|Open notes")
        ).click()
        expect(hao.get_by_label("Shared notes", exact=True)).to_be_visible()
        relay = Relay(tri, hao)
        where = tri.get_by_test_id("partner-where")
        relay.until(lambda: quick(where, re.compile("^Hao is in the room")))
        relay.until(
            lambda: quick(
                hao.get_by_test_id("partner-where"), re.compile("^Anh is in the room")
            )
        )
        print("ok  both people see each other in the room")

        # 3. Expand: the mentor focuses the whiteboard; the learner sees where.
        hao.get_by_role("button", name="Expand whiteboard").click()
        expect(hao.get_by_label("Shared notes", exact=True)).to_have_count(0)
        expect(hao.get_by_role("button", name="Show both")).to_be_visible()
        relay.until(lambda: quick(where, "Hao is looking at the whiteboard"))
        print("ok  expanding a pane shows the partner where you are")

        # 4. Follow: the learner's view follows the mentor's, then stops on a change.
        tri.get_by_role("button", name="Follow Hao").click()
        relay.until(
            lambda: expect(tri.get_by_label("Shared notes", exact=True)).to_have_count(
                0, timeout=600
            )
        )
        expect(
            tri.get_by_role("application", name="Whiteboard drawing area")
        ).to_be_visible()
        hao.get_by_role("button", name="Show both").click()
        hao.get_by_role("tab", name="Preview").click()
        relay.until(
            lambda: expect(tri.get_by_test_id("notes-preview")).to_be_visible(
                timeout=600
            )
        )
        tri.screenshot(path=str(OUT / "focus-room-follow.png"))
        tri.get_by_role("tab", name="Write").click()
        expect(tri.get_by_role("button", name="Follow Hao")).to_have_attribute(
            "aria-pressed", "false"
        )
        expect(tri.get_by_role("status")).to_contain_text("You stopped following")
        print("ok  follow mirrors the mentor's pane and tab; your own change stops it")

        # 5. Away: hiding the mentor's tab shows as stepped away.
        hao.evaluate(
            """() => {
              Object.defineProperty(document, 'visibilityState', {value: 'hidden', configurable: true});
              document.dispatchEvent(new Event('visibilitychange'));
            }"""
        )
        relay.until(lambda: quick(where, "Hao stepped away from the room"))
        print("ok  a hidden tab shows as stepped away")

        # 6. Mobile: no horizontal overflow.
        tri.set_viewport_size({"width": 390, "height": 844})
        width = tri.evaluate("document.documentElement.scrollWidth")
        assert width <= 390, f"horizontal overflow on mobile: {width}px"
        tri.screenshot(path=str(OUT / "focus-room-mobile.png"), full_page=True)
        print("ok  390px mobile")

        assert not errors, errors
        browser.close()
    print("PASS browser_focus_room")


if __name__ == "__main__":
    main()
