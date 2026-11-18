"""FG5 browser rehearsal: pre-session brief + provider failure/retry.

Run against run_learning_rehearsal.py with MENTORA_REHEARSAL_FAIL_FIRST=1 (first
provider call fails). Uses a deterministic test provider, so it is NOT real Gemini
evidence (FG5-3 is a separate, human-approved live check).

The brief lives in the study room (/study-room) and the revision in the wrap-up
(/post-session), one room per booked session (S4-23, S4-24).
"""

import re
from urllib.parse import quote
from uuid import uuid4

from connections_seed import accept_connections
from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:3039"
TOPIC = "Meowtor " + str(uuid4())[:8]
NOTES = "An AVL tree maintains heights. Balance factor is left height minus right height. Rotations rewire pointers in constant time."
CONSENT = "I agree to send the saved notes to Meowtor"


def signed_in(context, account, path, errors):
    page = context.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE + "/login?next=" + quote(path, safe=""))
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(lambda url: url.startswith(BASE + path.split("?")[0]))
    return page


def main():
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        learner_ctx = browser.new_context()
        accept_connections(learner_ctx, [("learner-tri", "mentor-hao")])

        learner = signed_in(
            learner_ctx, "Anh Tri (demo)", "/booking?mentor=mentor-hao", errors
        )
        learner.locator('[data-testid="slot"][data-state="available"]').first.click()
        learner.get_by_label("Session topic", exact=True).fill(TOPIC)
        learner.get_by_role("button", name="Confirm booking").click()
        learner.get_by_test_id("booking-done").get_by_role(
            "link", name="Open the study room"
        ).click()
        expect(learner).to_have_url(re.compile(r"/study-room\?workspace=.+"))
        wid = learner.url.split("workspace=")[1]

        # FG5-1: learner writes the brief; mentor sees it read-only; reload persists.
        learner.get_by_label("Brief goal").fill("Understand double rotations")
        learner.get_by_label("Brief stuck points").fill("LR vs RL choice")
        learner.get_by_role("button", name="Save brief").click()
        expect(learner.get_by_role("status")).to_have_text("Pre-session brief saved.")
        learner.reload()
        learner.get_by_text("Pre-session brief", exact=True).click()  # saved: collapsed
        expect(learner.get_by_label("Brief goal")).to_have_value(
            "Understand double rotations"
        )

        mentor = signed_in(
            browser.new_context(),
            "Hao Lam (demo)",
            "/study-room?workspace=" + wid,
            errors,
        )
        brief = mentor.get_by_label("Pre-session brief")
        expect(brief).to_contain_text("Understand double rotations")
        expect(brief).to_contain_text("LR vs RL choice")
        expect(mentor.get_by_label("Brief goal")).to_have_count(0)  # no edit control

        # Outsider cannot reach the room (and so not the brief).
        outsider = signed_in(
            browser.new_context(), "Minh Tran (demo)", "/learn", errors
        )
        outsider.goto(BASE + "/study-room?workspace=" + wid)
        expect(outsider.get_by_test_id("room-error")).to_contain_text(
            "Workspace not found."
        )
        expect(outsider.get_by_label("Pre-session brief")).to_have_count(0)

        # FG5-2: provider fails once; notes preserved; retry uses a new request and succeeds.
        learner.get_by_label("Shared notes", exact=True).fill(NOTES)
        learner.get_by_role("button", name="Save", exact=True).click()
        expect(learner.get_by_role("status")).to_have_text("Saved as version 1.")
        learner.get_by_role("button", name="End session").click()
        learner.get_by_test_id("confirm-complete").get_by_role(
            "button", name="End session"
        ).click()
        expect(learner).to_have_url(re.compile(r"/post-session\?workspace=.+"))
        expect(learner.get_by_test_id("wrap-state")).to_contain_text("Completed")
        learner.get_by_label(CONSENT).check()
        expect(learner.get_by_test_id("consents")).to_contain_text("You agreed")
        mentor.goto(BASE + "/post-session?workspace=" + wid)
        mentor.get_by_label(CONSENT).check()
        expect(mentor.get_by_role("status")).to_contain_text("You agreed")
        learner.reload()

        requests = []
        learner.on(
            "request",
            lambda r: (
                requests.append(r.post_data_json["request_id"])
                if r.url.endswith("/revisions") and r.method == "POST"
                else None
            ),
        )
        learner.get_by_role("button", name="Generate revision", exact=True).click()
        failed = learner.get_by_role("alert", name="Revision failed")
        expect(failed).to_contain_text("Nothing from this attempt was saved")
        failed.get_by_text("Study without AI").click()
        expect(failed.locator("pre")).to_have_text(NOTES)
        expect(learner.get_by_test_id("wrap-state")).to_contain_text("Completed")
        expect(learner.get_by_test_id("revision")).to_have_count(0)

        failed.get_by_role("button", name="Retry revision").click()
        expect(learner.get_by_test_id("revision")).to_be_visible()
        expect(learner.get_by_role("alert", name="Revision failed")).to_have_count(0)
        assert len(requests) == 2 and requests[0] != requests[1], requests
        learner.reload()
        expect(learner.get_by_test_id("revision")).to_have_count(1)
        assert not errors, errors
        browser.close()
    print(
        "PASS: FG5 brief (learner write, mentor read-only, persists, outsider denied) + provider failure keeps notes, retry uses a new request ID and succeeds."
    )


if __name__ == "__main__":
    main()
