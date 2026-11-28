"""SCRUM-87 / FG6: deep browser acceptance for the wrap-up quiz and flashcards.

Drives the real UI on the current ``post-session`` page: book a session, save notes,
end the session, both participants consent, generate revision, then answer quiz
questions and flip every flashcard. The stored revision contract is checked over
the learning API.

Run against a disposable database with the real provider selected by the server's
environment (``backend/.env``), plus the production web server on :3039::

    DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4_live_test \\
        MENTORA_DEMO_AUTH=1 backend/.venv/bin/python -m uvicorn \\
        mentora.main:app --app-dir backend --port 8039 --env-file backend/.env
    cd frontend && bun run start -p 3039
    backend/.venv/bin/python backend/tests/e2e/browser_quiz_flashcards.py

An isolated database and a real provider are deliberate: this is paid-provider
acceptance evidence, never the demo database ``mentora_s4``.
"""

import os
import re
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from connections_seed import accept_connections
from playwright.sync_api import BrowserContext, Page, expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
OUT = Path(os.getenv("MENTORA_E2E_OUT", "/tmp/mentora-quiz-evidence"))
OUT.mkdir(parents=True, exist_ok=True)
TOPIC = "Browser quiz " + str(uuid4())[:8]
NOTES = (
    "An AVL tree keeps heights. The balance factor is left height minus right "
    "height. Rotations rewire pointers in constant time."
)
DIFFICULTIES = {"easy", "medium", "hard"}
CONSENT = "I agree to send the saved notes to Meowtor"


def signed_in(context: BrowserContext, account: str, path: str, errors: list) -> Page:
    page = context.new_page()
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(BASE + "/login?next=" + quote(path, safe=""))
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(lambda url: url.startswith(BASE + path.split("?")[0]))
    return page


def workspace_snapshot(page: Page, wid: str) -> dict:
    return page.evaluate(
        """async (wid) => {
            const r = await fetch('/api/workspaces/' + encodeURIComponent(wid),
                {credentials: 'same-origin'});
            if (!r.ok) throw new Error('workspace fetch ' + r.status);
            return await r.json();
        }""",
        wid,
    )


def check_asset_contract(page: Page, wid: str) -> dict:
    snapshot = workspace_snapshot(page, wid)
    revisions = snapshot["revisions"]
    assert revisions, "no stored revision asset"
    for asset in revisions:
        quiz = asset["content"]["quiz"]
        assert 3 <= len(quiz) <= 5, len(quiz)
        for item in quiz:
            assert len(item["choices"]) == 4
            assert len(set(item["choices"])) == 4
            assert 0 <= item["correct_index"] <= 3
            assert item["answer"] == item["choices"][item["correct_index"]]
            assert item["question"].strip()
        cards = asset["content"]["flashcards"]
        assert 3 <= len(cards) <= 10, len(cards)
        for card in cards:
            assert card["question"].strip() and card["answer"].strip()
            assert card["difficulty"] in DIFFICULTIES
        assert asset["provider"] == "gemini", asset["provider"]
        assert asset["model"].strip(), "model label missing"
        assert asset["prompt_version"] == "notes-revision-v1"
        assert len(asset["source_sha256"]) == 64
    return revisions[0]


def exercise_revision(revision, content: dict):
    expect(revision.get_by_role("heading", name="Key ideas")).to_be_visible()
    expect(revision.get_by_role("heading", name="Three-day plan")).to_be_visible()
    expect(revision.get_by_role("heading", name="Flashcards")).to_be_visible()
    expect(
        revision.get_by_role("heading", name="Check your understanding")
    ).to_be_visible()

    quiz = content["quiz"]
    groups = revision.get_by_role("group", name=re.compile(r"Answers for question \d+"))
    expect(groups).to_have_count(len(quiz))

    # Question 1: choosing the stored correct answer reports success.
    first = quiz[0]
    group = groups.nth(0)
    group.get_by_role("button", name=first["answer"], exact=True).click()
    item = group.locator("xpath=..")
    expect(item.get_by_role("status")).to_contain_text("Correct.")
    expect(item.get_by_role("status")).to_contain_text(first["answer"])

    # Question 2: a wrong choice is marked and the right answer is still shown.
    second = quiz[1]
    wrong = next(
        choice
        for index, choice in enumerate(second["choices"])
        if index != second["correct_index"]
    )
    group = groups.nth(1)
    group.get_by_role("button", name=wrong, exact=True).click()
    item = group.locator("xpath=..")
    expect(item.get_by_role("status")).to_contain_text("Not quite.")
    expect(item.get_by_role("status")).to_contain_text(second["answer"])

    # Flashcards: reveal the answer, then step through every card.
    cards = content["flashcards"]
    card = revision.get_by_test_id("flashcard")
    expect(revision.get_by_text(f"Card 1 of {len(cards)}")).to_be_visible()
    for index, stored in enumerate(cards):
        expect(
            revision.get_by_text(f"Card {index + 1} of {len(cards)}")
        ).to_be_visible()
        expect(card).to_contain_text("Question")
        expect(card).to_contain_text(stored["difficulty"])
        card.click()
        expect(card).to_contain_text("Answer")
        expect(card).to_contain_text(stored["answer"])
        expect(card).to_contain_text("Tap to see the question")
        card.click()
        expect(card).to_contain_text("Tap to reveal the answer")
        if index < len(cards) - 1:
            revision.get_by_role("button", name="Next").click()
    revision.get_by_role("button", name="Previous").click()
    expect(
        revision.get_by_text(f"Card {len(cards) - 1} of {len(cards)}")
    ).to_be_visible()


def main():
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        learner_ctx = browser.new_context(viewport={"width": 1440, "height": 1050})
        accept_connections(learner_ctx, [("learner-tri", "mentor-hao")])
        mentor_ctx = browser.new_context(viewport={"width": 1280, "height": 1000})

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

        tri.get_by_label("Shared notes", exact=True).fill(NOTES)
        tri.get_by_role("button", name="Save", exact=True).click()
        expect(tri.get_by_role("status")).to_contain_text("Saved as version 1.")
        tri.get_by_role("button", name="End session").click()
        tri.get_by_test_id("confirm-complete").get_by_role(
            "button", name="End session"
        ).click()
        expect(tri).to_have_url(re.compile(r"/post-session\?workspace=.+"))

        tri.get_by_label(CONSENT).check()
        expect(tri.get_by_test_id("consents")).to_contain_text("You agreed")
        hao = signed_in(mentor_ctx, "Hao Lam (demo)", "/learn", errors)
        hao.goto(BASE + "/post-session?workspace=" + wid)
        hao.get_by_label(CONSENT).check()
        expect(hao.get_by_test_id("consents")).to_contain_text("You agreed")
        tri.reload()
        expect(tri.get_by_test_id("consents")).to_contain_text("Hao Lam (demo) agreed")

        tri.get_by_role("button", name="Generate revision").click()
        revision = tri.get_by_test_id("revision")
        expect(revision).to_be_visible(timeout=60_000)
        expect(revision).to_contain_text(re.compile(r"gemini / .+"))
        expect(revision).to_contain_text("From saved notes v1")

        latest = check_asset_contract(tri, wid)
        exercise_revision(revision, latest["content"])
        tri.screenshot(path=str(OUT / "quiz-flashcards.png"), full_page=True)

        # Reload keeps the saved suggestions and both interactions still work.
        tri.reload()
        revision = tri.get_by_test_id("revision")
        expect(revision).to_be_visible()
        exercise_revision(revision, latest["content"])

        # Generating again stores a second set; the newest stays on top.
        tri.get_by_role("button", name="Generate again").click()
        expect(tri.get_by_test_id("revision")).to_have_count(2, timeout=60_000)
        expect(
            tri.get_by_text(re.compile("Earlier suggestions \\(1\\)"))
        ).to_be_visible()
        assert len(workspace_snapshot(tri, wid)["revisions"]) == 2

        # The same source hash and prompt label describe both suggestions.
        assets = workspace_snapshot(tri, wid)["revisions"]
        assert {asset["source_sha256"] for asset in assets} == {
            assets[0]["source_sha256"]
        }
        assert {asset["prompt_version"] for asset in assets} == {"notes-revision-v1"}

        tri.reload()
        expect(tri.get_by_test_id("revision")).to_have_count(2)
        tri.set_viewport_size({"width": 390, "height": 844})
        tri.screenshot(path=str(OUT / "quiz-flashcards-mobile.png"), full_page=True)
        assert tri.evaluate("document.documentElement.scrollWidth<=innerWidth")

        assert not errors, errors
        browser.close()
    print(
        "PASS: live-provider revision exposes 3-5 quiz questions with four distinct "
        "choices and matching answers, 3-10 difficulty-tagged flashcards; the UI marks "
        "correct and wrong answers, flips and steps through every card, persists across "
        "reload, and a second generation is kept as an earlier suggestion."
    )


if __name__ == "__main__":
    main()
