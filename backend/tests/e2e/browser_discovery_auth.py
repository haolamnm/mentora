"""Real-browser check for Tri's Sprint 4 Day 1 screens (S4-03 SCRUM-55, S4-04 SCRUM-56).

Run against the API (:8039) and web (:3039) stack and a disposable Supabase
database whose name ends in ``_test``:

    MENTORA_E2E_DATABASE_URL=postgresql://postgres.<ref>:<password>@<pooler>:5432/mentora_browser_test?sslmode=require \
        uv run --project backend python backend/tests/e2e/browser_discovery_auth.py

Discovery and sign-in use the real API and database. Discovery is need-first: the
learner writes what they need and mentors are dealt one at a time (connect / skip; book
after the mentor accepts). Two cases inject responses with Playwright routing and say
so: a one-off network failure (to prove retry), and the onboarding form, whose server
endpoint belongs to S4-05. Those injected responses are test fixtures only; the app
never falls back to them.
"""

import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

import psycopg
from playwright.sync_api import Page, expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
DB = os.getenv("MENTORA_E2E_DATABASE_URL", "").strip()
if not DB:
    raise RuntimeError(
        "MENTORA_E2E_DATABASE_URL is not set; point it at a disposable *_test database"
    )
if not urlsplit(DB).path.lstrip("/").endswith("_test"):
    raise RuntimeError("Refusing to seed a database whose name does not end in _test")
OUT = Path(
    os.getenv(
        "MENTORA_E2E_OUT",
        Path(__file__).resolve().parents[3] / "docs/pa4-implementation/screenshots",
    )
)
OUT.mkdir(parents=True, exist_ok=True)

# Synthetic mentors so ranking, pagination and the "no open slots" state are exercised.
EXTRA = [
    (
        f"e2e-mentor-{i:02d}",
        f"E2E Mentor {i:02d}",
        ["cs162"] if i % 2 else ["mth251"],
        ["computer science"] if i % 2 else ["mathematics"],
        "university" if i % 3 else "high_school",
    )
    for i in range(1, 13)
]


def seed():
    with psycopg.connect(DB) as conn:
        for uid, name, courses, subjects, level in EXTRA:
            conn.execute(
                "INSERT INTO users VALUES (%s,%s,'mentor') ON CONFLICT DO NOTHING",
                (uid, name),
            )
            conn.execute(
                """INSERT INTO mentor_profiles(user_id,bio,courses,subjects,school_level,published)
                VALUES (%s,%s,%s,%s,%s,true) ON CONFLICT (user_id) DO NOTHING""",
                (
                    uid,
                    f"Synthetic test mentor for {courses[0].upper()}.",
                    courses,
                    subjects,
                    level,
                ),
            )


def sign_in(page: Page, account: str):
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()


def main():
    seed()
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(
            viewport={"width": 1440, "height": 1000}, reduced_motion="reduce"
        )
        page = ctx.new_page()
        page.on("pageerror", lambda e: errors.append(str(e)))

        # 1. Protected page while signed out -> login with return path; Google honestly unavailable.
        page.goto(BASE + "/discover?course=CS162&goal=AVL+rotations")
        expect(page).to_have_url(
            BASE
            + "/login?next=%2Fdiscover%3Fcourse%3DCS162%26goal%3DAVL%2Brotations&reason=signin"
        )
        expect(page.get_by_test_id("google-unavailable")).to_be_visible()
        page.wait_for_timeout(1200)  # let the one-off flashcard entrance finish
        page.screenshot(path=OUT / "s4-03-login-desktop.png")
        print("ok  signed-out /discover redirects to /login with next")

        # 2. Demo sign-in returns to the original search; results come from the API.
        sign_in(page, "Anh Tri (demo)")
        expect(page).to_have_url(BASE + "/discover?course=CS162&goal=AVL+rotations")
        expect(page.get_by_label("What are you stuck on?")).to_have_value(
            "AVL rotations"
        )
        expect(page.get_by_label("Course code")).to_have_value("CS162")
        # Compare view is the default: every result side by side, best fit first.
        tiles = page.get_by_test_id("mentor-tile")
        expect(tiles).to_have_count(7)
        expect(tiles.first).to_contain_text("Hao Lam (demo)")
        expect(tiles.first).to_contain_text("#1")
        page.screenshot(path=OUT / "s4-04-discover-compare.png", full_page=True)
        page.get_by_role("button", name="One at a time").click()
        card = page.get_by_test_id("mentor-card")
        expect(card).to_contain_text("Hao Lam (demo)")
        fit = page.get_by_test_id("fit-reasons")
        expect(fit).to_contain_text("Their profile covers “AVL”, which you asked about")
        expect(fit).to_contain_text("Teaches CS162, the course you added")
        expect(card.locator("mark").first).to_have_text("AVL")
        position = page.get_by_test_id("deck-position")
        expect(position).to_have_text("1 of 7")  # Hao + 6 odd-numbered CS162 mentors
        page.screenshot(path=OUT / "s4-04-discover-results-desktop.png", full_page=True)
        print("ok  sign-in returns to the need-first deck with API results")

        # 3. Refresh keeps the same stored-data query.
        page.reload()
        expect(page.get_by_test_id("mentor-card")).to_contain_text("Hao Lam (demo)")
        print("ok  refresh re-runs the same query")

        # 3b. Trust details: initials avatar and grade-check status from real data; profile
        # text and track record are UI mocks until S4-06/S4-28/S4-35, and must say "Sample".
        expect(
            card.get_by_role("img", name="Hao Lam (demo), no photo yet")
        ).to_be_visible()
        # The badge follows the stored credential status (other journeys may have
        # approved one for this mentor on the same disposable database).
        checked = page.request.get(BASE + "/api/mentors/mentor-hao").json()
        status = checked.get("credential_status") or "unverified"
        expect(card).to_contain_text(
            "Grades checked by Mentora"
            if status in ("verified", "approved")
            else "Grades not checked yet"
            if status == "unverified"
            else re.compile("Grades")
        )
        expect(card).to_contain_text("Third-year computer science student")
        expect(card.get_by_text("Sample", exact=True).first).to_be_visible()
        expect(page.get_by_test_id("track-record")).to_contain_text(
            "placeholders until reputation and progress data"
        )
        page.screenshot(path=OUT / "s4-04-discover-track-record.png", full_page=True)
        print("ok  mentor card: real avatar/status, mocked details labelled Sample")

        # 4. Keyboard connect/skip, requests pile, back, booking only after acceptance.
        deck = page.locator('[aria-roledescription="mentor deck"]')
        deck.focus()
        page.keyboard.press("ArrowRight")
        pile = page.get_by_test_id("requests-pile")
        expect(pile).to_contain_text("Hao Lam (demo)")
        expect(pile).to_contain_text("Waiting for reply")
        expect(position).to_have_text("2 of 7")
        expect(page.get_by_test_id("connect-action")).to_have_attribute(
            "data-state", "none"
        )
        page.keyboard.press("ArrowLeft")
        expect(position).to_have_text("3 of 7")
        # Pointer drag to the right asks to connect, like a swipe on a phone.
        box = page.get_by_test_id("mentor-card").bounding_box()
        y = box["y"] + box["height"] / 2
        page.mouse.move(box["x"] + 200, y)
        page.mouse.down()
        page.mouse.move(box["x"] + 300, y, steps=4)
        page.mouse.move(box["x"] + 420, y, steps=4)
        page.mouse.up()
        expect(position).to_have_text("4 of 7")
        # A short, fast flick to the left throws the card away (skip).
        box = page.get_by_test_id("mentor-card").bounding_box()
        y = box["y"] + box["height"] * 0.7
        page.mouse.move(box["x"] + 400, y)
        page.mouse.down()
        page.mouse.move(box["x"] + 340, y, steps=2)
        page.mouse.up()
        expect(position).to_have_text("5 of 7")
        page.get_by_role("button", name="Back to the previous mentor").click()
        expect(position).to_have_text("4 of 7")
        expect(pile.get_by_role("listitem")).to_have_count(2)
        for _ in range(3):
            page.get_by_role("button", name="Back to the previous mentor").click()
        expect(position).to_have_text("1 of 7")
        expect(page.get_by_test_id("connect-action")).to_have_attribute(
            "data-state", "pending"
        )
        # The mentor accepts (sample store until /api/connections exists; the
        # mentor side is covered by browser_connections.py). Booking then opens.
        page.evaluate(
            """() => { const k = 'mentora:sample-connections';
            const all = JSON.parse(localStorage.getItem(k) || '[]');
            localStorage.setItem(k, JSON.stringify(all.map(c =>
              c.mentor.id === 'mentor-hao' ? { ...c, status: 'accepted' } : c))); }"""
        )
        page.reload()
        expect(position).to_have_text("1 of 7")
        page.get_by_role("link", name="Book a time with Hao Lam (demo)").click()
        expect(page).to_have_url(
            BASE + "/booking?mentor=mentor-hao&course=CS162&topic=AVL+rotations"
        )
        print(
            "ok  connect/skip by keyboard and drag, requests pile, back, booking after accept"
        )

        # 5. Paging: the deck fetches more mentors as the learner moves through it.
        page.goto(BASE + "/discover")
        expect(position).to_have_text("1 of 13")
        deck.focus()
        for i in range(2, 14):
            page.keyboard.press("ArrowLeft")
            expect(position).to_have_text(f"{i} of 13")
        page.keyboard.press("ArrowLeft")
        expect(page.get_by_test_id("deck-end")).to_be_visible()
        page.get_by_role("button", name="Go through again").click()
        expect(position).to_have_text("1 of 13")
        print("ok  deck pages 10 -> 13 and ends with a clear state")

        # 6. No results, then start over.
        page.get_by_text("Add details (optional)").click()
        page.get_by_label("Course code").fill("ZZZ999")
        page.get_by_role("button", name="Show my mentors").click()
        expect(page.get_by_test_id("no-results")).to_be_visible()
        expect(page).to_have_url(BASE + "/discover?course=ZZZ999")
        page.screenshot(path=OUT / "s4-04-discover-no-results.png")
        page.get_by_test_id("no-results").get_by_role(
            "button", name="Start over"
        ).click()
        expect(page).to_have_url(BASE + "/discover")
        expect(page.get_by_test_id("mentor-card")).to_be_visible()
        print("ok  no-results state and start over")

        # 7. Injected one-off network failure -> error with retry (fixture: aborted request).
        page.route("**/api/mentors?*", lambda route: route.abort())
        page.get_by_label("What are you stuck on?").fill("cây AVL")
        page.get_by_role("button", name="Show my mentors").click()
        alert = page.get_by_role("alert").filter(has_text="Cannot reach Mentora")
        expect(alert).to_contain_text("Cannot reach Mentora")
        page.screenshot(path=OUT / "s4-04-discover-error.png")
        page.unroute("**/api/mentors?*")
        alert.get_by_role("button", name="Try again").click()
        expect(page.get_by_test_id("mentor-card")).to_contain_text("Hao Lam (demo)")
        print("ok  network failure shows error; retry recovers")

        # 8. Mentor accounts can browse but not book.
        page.get_by_role("button", name="Sign out").click()
        expect(page).to_have_url(BASE + "/login")
        sign_in(page, "Hao Lam (demo)")
        expect(page).to_have_url(BASE + "/discover")
        page.goto(BASE + "/discover?goal=AVL")
        expect(
            page.get_by_text("Only learner accounts can ask mentors to connect")
        ).to_be_visible()
        print("ok  sign-out works; mentor cannot book")

        # 9. Expired/invalid session cookie -> login explains expiry.
        ctx.add_cookies(
            [{"name": "mentora_session", "value": "expired-token", "url": BASE}]
        )
        page.goto(BASE + "/discover")
        expect(page).to_have_url(BASE + "/login?next=%2Fdiscover&reason=expired")
        expect(page.get_by_role("status")).to_contain_text("Your session expired")
        print("ok  expired session explained on login")

        # 10. Google callback error codes (denied consent).
        page.goto(BASE + "/login?error=access_denied")
        expect(page.get_by_test_id("login-error")).to_contain_text(
            "did not grant consent"
        )
        page.screenshot(path=OUT / "s4-03-login-denied-consent.png")
        print("ok  denied-consent message")

        # 11. Onboarding contract (S4-05 endpoints injected; see module docstring).
        onboard = browser.new_context(viewport={"width": 1280, "height": 1000})
        op = onboard.new_page()
        op.on("pageerror", lambda e: errors.append(str(e)))
        posted: dict = {}
        pending_user = {
            "id": "u-new",
            "name": "New Student",
            "role": "learner",
            "status": "pending",
            "email": "new@example.com",
        }

        def me(route):
            if posted.get("onboarding"):
                route.fulfill(
                    json={
                        **pending_user,
                        "role": posted["onboarding"]["role"],
                        "status": "active",
                    }
                )
            else:
                route.fulfill(json=pending_user)

        def onboarding(route):
            body = json.loads(route.request.post_data or "{}")
            posted["onboarding"] = body
            route.fulfill(
                json={
                    "user": {**pending_user, "role": body["role"], "status": "active"},
                    "redirect_to": body.get("next", "/discover"),
                }
            )

        def profile(route):
            posted["profile"] = json.loads(route.request.post_data or "{}")
            route.fulfill(json={**posted["profile"], "user_id": "u-new"})

        op.route("**/api/me", me)
        op.route("**/api/auth/onboarding", onboarding)
        op.route("**/api/mentors/me/profile", profile)

        def credential(route):
            posted["credential"] = json.loads(route.request.post_data or "{}")
            route.fulfill(
                status=201,
                json={
                    "id": "00000000-0000-0000-0000-000000000001",
                    "mentor_id": "u-new",
                    **posted["credential"],
                    "status": "pending",
                    "submitted_at": "2026-11-17T00:00:00Z",
                    "decision_reason": None,
                },
            )

        op.route("**/api/mentors/me/credentials", credential)
        op.route(
            "**/api/mentors?*",
            lambda route: route.fulfill(
                json={
                    "items": [],
                    "total": 0,
                    "limit": 10,
                    "offset": 0,
                    "strategy": "test",
                }
            ),
        )
        op.goto(BASE + "/onboarding?next=%2Fdiscover")
        step = op.get_by_test_id("onboarding-step")
        # Step 1: learner or mentor only; admin never offered.
        expect(op.get_by_role("radio")).to_have_count(2)
        expect(op.get_by_text("Administrator", exact=False).first).to_be_visible()
        op.get_by_role("button", name="Continue").click()
        expect(
            op.get_by_text("Choose whether you want to learn or to mentor.")
        ).to_be_visible()
        op.get_by_text("I can help someone").click()
        expect(op.get_by_test_id("onboarding-preview")).to_have_attribute(
            "data-kind", "mentor"
        )
        op.get_by_role("button", name="Continue").click()
        # Step 2: name required, school level optional.
        expect(step).to_have_attribute("data-step", "2")
        op.get_by_label("Display name").fill("")
        op.get_by_role("button", name="Continue").click()
        expect(op.get_by_text("Enter the name other people will see.")).to_be_visible()
        op.screenshot(path=OUT / "s4-03-onboarding-validation.png")
        op.get_by_label("Display name").fill("New Student")
        op.get_by_label("University", exact=True).check()
        op.get_by_role("button", name="Continue").click()
        # Step 3: what they can help with, in their own words; codes are optional.
        expect(step).to_have_attribute("data-step", "3")
        op.get_by_role("button", name="Save and continue").click()
        expect(
            op.get_by_text("Add at least one thing you can help with")
        ).to_be_visible()
        tags = op.get_by_label("Things you can help with")
        tags.fill("AVL trees")
        tags.press("Enter")
        tags.fill("cs 162, IELTS speaking")
        tags.press("Enter")
        op.get_by_label("How do you like to help?").fill("Drawings first.")
        preview = op.get_by_test_id("onboarding-preview")
        expect(preview).to_contain_text("New Student")
        expect(preview).to_contain_text("IELTS speaking")
        expect(preview).to_contain_text("CS162")
        op.screenshot(path=OUT / "s4-03-onboarding-mentor.png")
        op.get_by_role("button", name="Save and continue").click()
        # Step 4 (mentors only): grade evidence for the Mentora team, skippable.
        expect(step).to_have_attribute("data-step", "4")
        expect(op.get_by_test_id("verify-step")).to_be_visible()
        expect(op.get_by_role("button", name="Back")).to_have_count(0)
        op.get_by_role("button", name="Send for checking").click()
        expect(op.get_by_text("Paste a link or describe your evidence")).to_be_visible()
        op.get_by_text("Certificate", exact=True).click()
        op.get_by_label("Link or description").fill("https://drive.example/ielts 7.5")
        op.screenshot(path=OUT / "s4-03-onboarding-verify.png")
        op.get_by_role("button", name="Send for checking").click()
        expect(op).to_have_url(BASE + "/discover")
        assert posted["credential"] == {
            "kind": "certificate",
            "evidence": "https://drive.example/ielts 7.5",
        }, posted
        assert posted["onboarding"] == {
            "role": "mentor",
            "school_level": "university",
            "display_name": "New Student",
            "next": "/discover",
        }, posted
        assert posted["profile"]["courses"] == ["CS162"], posted
        assert posted["profile"]["subjects"] == ["AVL trees", "IELTS speaking"], posted
        assert posted["profile"]["published"] is True, posted

        # A learner's own words go straight into discovery.
        posted.clear()
        op.goto(BASE + "/onboarding?next=%2Fdiscover")
        op.get_by_text("stuck on something").click()
        op.get_by_role("button", name="Continue").click()
        op.get_by_label("Display name").fill("New Student")
        op.get_by_role("button", name="Continue").click()
        op.get_by_label("Say it the way you").fill("AVL rotations before Friday")
        expect(op.get_by_test_id("onboarding-preview")).to_contain_text(
            "AVL rotations before Friday"
        )
        op.screenshot(path=OUT / "s4-03-onboarding-learner.png")
        op.get_by_role("button", name="Show me mentors").click()
        expect(op).to_have_url(BASE + "/discover?goal=AVL+rotations+before+Friday")
        assert posted["onboarding"]["school_level"] is None, posted
        print(
            "ok  onboarding: admin not offered, validation, mentor profile saved, return navigation"
        )

        # 12. Mobile layout of discovery and login.
        mobile = browser.new_context(
            viewport={"width": 390, "height": 844}, is_mobile=True
        )
        mp = mobile.new_page()
        mp.goto(BASE + "/login?next=%2Fdiscover%3Fgoal%3DAVL%2Brotations")
        sign_in(mp, "Minh Tran (demo)")
        expect(mp.get_by_test_id("mentor-tile").first).to_contain_text("Hao Lam (demo)")
        width = mp.evaluate("document.documentElement.scrollWidth")
        assert width <= 390, f"horizontal overflow on mobile grid: {width}px"
        mp.get_by_role("button", name="One at a time").click()
        expect(mp.get_by_test_id("mentor-card")).to_contain_text("Hao Lam (demo)")
        width = mp.evaluate("document.documentElement.scrollWidth")
        assert width <= 390, f"horizontal overflow on mobile: {width}px"
        mp.screenshot(path=OUT / "s4-04-discover-mobile.png", full_page=True)
        mp.get_by_role("button", name="Skip").click()
        expect(mp.get_by_test_id("deck-position")).to_have_text("2 of 13")
        expect(mp.get_by_test_id("mentor-card")).to_be_in_viewport()
        print("ok  mobile deck has no horizontal overflow; skip moves to the next card")

        browser.close()
    assert not errors, errors
    print("PASS browser_discovery_auth")


if __name__ == "__main__":
    main()
