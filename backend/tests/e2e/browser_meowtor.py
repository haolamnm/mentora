"""FG5 browser rehearsal: pre-session brief + provider failure/retry.

Run against run_learning_rehearsal.py with MENTORA_REHEARSAL_FAIL_FIRST=1 (first
provider call fails). Uses a deterministic test provider, so it is NOT real Gemini
evidence (FG5-3 is a separate, human-approved live check).
"""

from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:3039"
TOPIC = "Meowtor " + str(uuid4())[:8]
NOTES = "An AVL tree maintains heights. Balance factor is left height minus right height. Rotations rewire pointers in constant time."
CONSENT = "I consent to sending the saved notes for revision generation."


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        learner = browser.new_context().new_page()
        mentor = browser.new_context().new_page()
        errors = []
        learner.on("pageerror", lambda e: errors.append(str(e)))
        mentor.on("pageerror", lambda e: errors.append(str(e)))

        learner.goto(BASE + "/learn")
        learner.get_by_label("Local demo account", exact=True).select_option(
            "learner-tri"
        )
        expect(learner.get_by_text("Signed in as", exact=False)).to_contain_text(
            "Anh Tri"
        )
        learner.goto(BASE + "/booking?mentor=mentor-hao")
        learner.locator('[data-testid="slot"][data-state="available"]').first.click()
        learner.get_by_label("Session topic", exact=True).fill(TOPIC)
        learner.get_by_role("button", name="Confirm booking").click()
        expect(learner.get_by_role("status")).to_contain_text("Booking confirmed")
        learner.get_by_role("link", name="Open learning workspace").last.click()
        learner.get_by_role("button", name=TOPIC, exact=False).click()

        # FG5-1: learner writes the brief; mentor sees it read-only; reload persists.
        learner.get_by_label("Brief goal").fill("Understand double rotations")
        learner.get_by_label("Brief stuck points").fill("LR vs RL choice")
        learner.get_by_role("button", name="Save brief").click()
        expect(learner.get_by_role("status")).to_have_text("Pre-session brief saved.")
        learner.reload()
        expect(learner.get_by_label("Brief goal")).to_have_value(
            "Understand double rotations"
        )
        wid = learner.url.split("workspace=")[1]

        mentor.goto(BASE + "/learn")
        mentor.get_by_label("Local demo account", exact=True).select_option(
            "mentor-hao"
        )
        mentor.get_by_role("button", name=TOPIC, exact=False).click()
        brief = mentor.get_by_label("Pre-session brief")
        expect(brief).to_contain_text("Understand double rotations")
        expect(brief).to_contain_text("LR vs RL choice")
        expect(mentor.get_by_label("Brief goal")).to_have_count(0)  # no edit control

        # Outsider cannot reach the workspace (and so not the brief).
        outsider = browser.new_context().new_page()
        outsider.goto(BASE + "/learn")
        outsider.get_by_label("Local demo account", exact=True).select_option(
            "learner-minh"
        )
        expect(outsider.get_by_text("Signed in as", exact=False)).to_contain_text(
            "Minh Tran"
        )
        outsider.goto(BASE + "/learn?workspace=" + wid)
        expect(outsider.locator("p[role=alert]")).to_have_text("Workspace not found.")
        expect(outsider.get_by_label("Pre-session brief")).to_have_count(0)

        # FG5-2: provider fails once; notes preserved; retry uses a new request and succeeds.
        learner.get_by_label("Shared notes", exact=True).fill(NOTES)
        learner.get_by_role("button", name="Save notes & board", exact=True).click()
        expect(learner.get_by_role("status")).to_have_text(
            "Notes and whiteboard saved."
        )
        mentor.reload()
        mentor.get_by_label(CONSENT).check()
        expect(mentor.get_by_role("status")).to_have_text("Your AI consent is saved.")
        learner.get_by_label(CONSENT).check()
        expect(learner.get_by_role("status")).to_have_text("Your AI consent is saved.")
        learner.get_by_role("button", name="Complete session", exact=True).click()
        expect(learner.get_by_role("status")).to_contain_text("Session completed")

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
        expect(learner.get_by_label("Shared notes", exact=True)).to_have_value(NOTES)
        expect(
            learner.get_by_text("Session completed", exact=False).first
        ).to_be_visible()
        expect(
            learner.get_by_role("heading", name="Revision suggestions")
        ).to_have_count(0)

        failed.get_by_role("button", name="Retry revision").click()
        expect(
            learner.get_by_role("heading", name="Revision suggestions")
        ).to_be_visible()
        expect(learner.get_by_role("alert", name="Revision failed")).to_have_count(0)
        assert len(requests) == 2 and requests[0] != requests[1], requests
        learner.reload()
        expect(
            learner.get_by_role("heading", name="Revision suggestions")
        ).to_have_count(1)
        assert not errors, errors
        browser.close()
    print(
        "PASS: FG5 brief (learner write, mentor read-only, persists, outsider denied) + provider failure keeps notes, retry uses a new request ID and succeeds."
    )


if __name__ == "__main__":
    main()
