"""SCRUM-87 / FG6 follow-up: deep browser acceptance for quiz and flashcards.

Run only against ``run_learning_rehearsal.py`` (isolated DB, deterministic test
provider) with the Next.js production build on :3039. This is not live-AI evidence.
"""

from pathlib import Path
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

BASE = "http://127.0.0.1:3039"
OUT = Path("/tmp/mentora-quiz-evidence")
OUT.mkdir(exist_ok=True)
TOPIC = "Browser quiz " + str(uuid4())[:8]
NOTES = (
    "An AVL tree keeps heights. The balance factor is left height minus right "
    "height. Rotations rewire pointers in constant time."
)
DIFFICULTIES = {"easy", "medium", "hard"}


def check_asset_contract(page):
    payload = page.evaluate(
        """async () => {
            const wid = new URLSearchParams(location.search).get('workspace');
            const r = await fetch('/api/workspaces/' + encodeURIComponent(wid),
                {credentials: 'same-origin'});
            const data = await r.json();
            return data.revisions.map(rev => ({
                quiz: rev.content.quiz,
                flashcards: rev.content.flashcards,
                provider: rev.provider,
                model: rev.model,
                prompt: rev.prompt_version,
                sha: rev.source_sha256,
            }));
        }"""
    )
    assert payload, "no stored revision asset"
    for asset in payload:
        assert 3 <= len(asset["quiz"]) <= 5
        for item in asset["quiz"]:
            assert len(item["choices"]) == 4
            assert len(set(item["choices"])) == 4
            assert 0 <= item["correct_index"] <= 3
            assert item["answer"] == item["choices"][item["correct_index"]]
            assert item["question"].strip()
        assert 3 <= len(asset["flashcards"]) <= 10
        for card in asset["flashcards"]:
            assert card["question"].strip() and card["answer"].strip()
            assert card["difficulty"] in DIFFICULTIES
        assert asset["provider"] == "test-only"
        assert asset["model"] == "deterministic-fixture"
        assert asset["prompt"] == "notes-revision-v1"
        assert len(asset["sha"]) == 64
    return payload


def exercise_revision(revision):
    expect(revision.get_by_role("heading", name="Concept summary")).to_be_visible()
    expect(revision.get_by_role("heading", name="Three-day plan")).to_be_visible()
    expect(
        revision.get_by_role("heading", name="Check your understanding")
    ).to_be_visible()
    expect(revision.get_by_role("heading", name="Flashcards")).to_be_visible()

    details = revision.locator("details")
    expect(details).to_have_count(6)

    quiz = revision.locator("details:has(ol[type=A])")
    expect(quiz).to_have_count(3)
    for index in range(3):
        item = quiz.nth(index)
        question = (item.locator("summary").text_content() or "").strip()
        assert question
        item.locator("summary").click()
        choices = item.locator("ol[type=A] li")
        expect(choices).to_have_count(4)
        answer = (item.locator("p").text_content() or "").strip()
        assert answer.startswith("Answer: "), repr(answer)
        assert answer.removeprefix("Answer: ").strip() in [
            (choices.nth(i).text_content() or "").strip() for i in range(4)
        ]

    cards = revision.locator("details:not(:has(ol[type=A]))")
    expect(cards).to_have_count(3)
    for index in range(3):
        card = cards.nth(index)
        summary = card.locator("summary")
        question = (summary.text_content() or "").strip()
        assert question
        assert any(tag in question for tag in DIFFICULTIES)
        summary.click()
        assert (card.locator("p").text_content() or "").strip()


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        learner_ctx = browser.new_context(viewport={"width": 1440, "height": 1050})
        page = learner_ctx.new_page()
        mentor_ctx = browser.new_context(viewport={"width": 1280, "height": 1000})
        other = mentor_ctx.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        other.on("pageerror", lambda error: errors.append(str(error)))

        page.goto(BASE + "/booking")
        page.get_by_label("Local demo account").select_option("learner-tri")
        page.locator('[data-testid="slot"][data-state="available"]').first.click()
        page.get_by_label("Session topic", exact=True).fill(TOPIC)
        page.get_by_role("button", name="Confirm booking").click()
        expect(page.get_by_role("status")).to_contain_text("Booking confirmed")

        page.get_by_role("link", name="Open learning workspace").last.click()
        page.get_by_role("button", name=TOPIC, exact=False).click()
        page.get_by_label("Shared notes", exact=True).fill(NOTES)
        page.get_by_role("button", name="Save notes & board", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text(
            "Notes and whiteboard saved."
        )

        other.goto(BASE + "/learn")
        other.get_by_label("Local demo account").select_option("mentor-hao")
        other.get_by_role("button", name=TOPIC, exact=False).click()
        consent = "I consent to sending the saved notes for revision generation."
        other.get_by_label(consent).check()
        expect(other.get_by_role("status")).to_have_text("Your AI consent is saved.")
        page.get_by_label(consent).check()
        expect(page.get_by_role("status")).to_have_text("Your AI consent is saved.")

        page.get_by_role("button", name="Complete session", exact=True).click()
        expect(page.get_by_role("status")).to_contain_text("Session completed")
        page.get_by_role("button", name="Generate revision", exact=True).click()
        revisions = page.get_by_role("region", name="Saved revision")
        expect(revisions).to_have_count(1)
        exercise_revision(revisions.first)
        assets = check_asset_contract(page)
        assert len(assets) == 1

        page.screenshot(path=str(OUT / "quiz-flashcards.png"), full_page=True)
        page.reload()
        revisions = page.get_by_role("region", name="Saved revision")
        expect(revisions).to_have_count(1)
        exercise_revision(revisions.first)
        assert len(check_asset_contract(page)) == 1

        page.get_by_role("button", name="Generate another revision").click()
        expect(revisions).to_have_count(2)
        exercise_revision(revisions.last)
        assets = check_asset_contract(page)
        assert len(assets) == 2
        assert {asset["sha"] for asset in assets} == {assets[0]["sha"]}

        page.reload()
        expect(page.get_by_role("region", name="Saved revision")).to_have_count(2)
        expect(
            page.get_by_text("Notes v1 · test-only / deterministic-fixture")
        ).to_have_count(2)
        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path=str(OUT / "quiz-flashcards-mobile.png"), full_page=True)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")

        assert not errors, errors
        browser.close()
    print(
        "PASS: generated revision exposes 3 quiz questions with four distinct choices "
        "and matching answers, 3 difficulty-tagged flashcards with revealable answers, "
        "stable source hash/provider/prompt labels, and both revisions persist after "
        "reload on desktop and mobile. Fake provider: test-only/deterministic-fixture."
    )


if __name__ == "__main__":
    main()
