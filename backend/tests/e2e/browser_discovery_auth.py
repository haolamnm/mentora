"""Real-browser check for Tri's Sprint 4 Day 1 screens (S4-03 SCRUM-55, S4-04 SCRUM-56).

Run against a local rehearsal stack (scripts/start_sprint4.sh, or API :8039 + web :3039
with MENTORA_DEMO_AUTH=1) and its own disposable database:

    MENTORA_E2E_DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4 \
        uv run --project backend python backend/tests/browser_discovery_auth.py

Discovery and sign-in use the real API and database. Discovery is need-first: the\nlearner writes what they need and mentors are dealt one at a time (keep / skip / book). Two cases inject responses with
Playwright routing and say so: a one-off network failure (to prove retry), and the
onboarding form, whose server endpoint belongs to S4-05 and is not merged yet. Those
injected responses are test fixtures only; the app never falls back to them.
"""

import json
import os
from pathlib import Path

import psycopg
from playwright.sync_api import Page, expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
DB = os.getenv(
    "MENTORA_E2E_DATABASE_URL", "postgresql://postgres@127.0.0.1:55440/mentora_s4"
)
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


def seed_track_record():
    """Two completed past sessions of E2E Mentor 01 with one learner (a returning learner)."""
    with psycopg.connect(DB) as conn:
        for n, day in [(1, 3), (2, 2)]:
            start = f"now() - interval '{day} days'"
            conn.execute(
                f"""INSERT INTO slots(id,mentor_id,starts_at,ends_at)
                VALUES (%s,'e2e-mentor-01',date_trunc('hour',{start}),
                        date_trunc('hour',{start}) + interval '1 hour')
                ON CONFLICT DO NOTHING""",
                (f"e2e-past-slot-{n}",),
            )
            conn.execute(
                """INSERT INTO bookings(id,slot_id,learner_id,mentor_id,topic)
                VALUES (%s,%s,'learner-minh','e2e-mentor-01','Synthetic past session')
                ON CONFLICT DO NOTHING""",
                (f"e2e-past-booking-{n}", f"e2e-past-slot-{n}"),
            )
            conn.execute(
                """INSERT INTO workspaces(id,booking_id,completed_at)
                VALUES (%s,%s,now()) ON CONFLICT DO NOTHING""",
                (f"e2e-past-ws-{n}", f"e2e-past-booking-{n}"),
            )


def sign_in(page: Page, account: str):
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()


def main():
    seed()
    seed_track_record()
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

        # 3b. Trust details: initials avatar, self-reported text labelled, real track record.
        expect(
            card.get_by_role("img", name="Hao Lam (demo), no photo yet")
        ).to_be_visible()
        expect(card).to_contain_text("Grades not checked yet")
        expect(page.get_by_test_id("track-record")).to_contain_text("New on Mentora")
        page.goto(BASE + "/discover?course=CS162")
        page.locator('[aria-roledescription="mentor deck"]').focus()
        page.keyboard.press("ArrowLeft")
        expect(card).to_contain_text("E2E Mentor 01")
        record = page.get_by_test_id("track-record")
        expect(record.get_by_text("Sessions completed").locator("..")).to_contain_text(
            "2"
        )
        expect(record.get_by_text("Learners helped").locator("..")).to_contain_text("1")
        expect(record).to_contain_text("1 learner came back for another session")
        expect(page.get_by_test_id("fit-reasons")).to_contain_text(
            "Has already helped 1 learner on Mentora, and 1 came back for more"
        )
        page.screenshot(path=OUT / "s4-04-discover-track-record.png", full_page=True)
        page.goto(BASE + "/discover?course=CS162&goal=AVL+rotations")
        print("ok  mentor card shows avatar, verification and stored track record")

        # 4. Keyboard keep/skip, mentor without slots, kept pile, back, booking handoff.
        deck = page.locator('[aria-roledescription="mentor deck"]')
        deck.focus()
        page.keyboard.press("ArrowRight")
        expect(page.get_by_test_id("kept-pile")).to_contain_text("Hao Lam (demo)")
        expect(position).to_have_text("2 of 7")
        expect(
            page.get_by_role("button", name="No open times right now")
        ).to_be_disabled()
        page.keyboard.press("ArrowLeft")
        expect(position).to_have_text("3 of 7")
        # Pointer drag to the right keeps the mentor, like a swipe on a phone.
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
        expect(page.get_by_test_id("kept-pile").get_by_role("listitem")).to_have_count(
            2
        )
        for _ in range(3):
            page.get_by_role("button", name="Back to the previous mentor").click()
        expect(position).to_have_text("1 of 7")
        page.get_by_role("link", name="Book a time with Hao Lam (demo)").click()
        expect(page).to_have_url(BASE + "/booking?mentor=mentor-hao&course=CS162")
        print("ok  keep/skip by keyboard and drag, kept pile, back, booking handoff")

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
            page.get_by_text("Only learner accounts can book sessions")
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
        expect(op.get_by_role("radio")).to_have_count(
            2
        )  # learner + mentor only; admin never offered
        expect(op.get_by_text("Administrator", exact=False).first).to_be_visible()
        op.get_by_label("Display name").fill("")
        op.get_by_role("button", name="Continue").click()
        expect(
            op.get_by_text("Choose whether you want to learn or to mentor.")
        ).to_be_visible()
        expect(
            op.get_by_text("Enter the name other students will see.")
        ).to_be_visible()
        expect(op.get_by_text("Choose your school level.")).to_be_visible()
        op.screenshot(path=OUT / "s4-03-onboarding-validation.png")
        op.get_by_text("Mentor", exact=True).click()
        op.get_by_label("Display name").fill("New Student")
        op.get_by_label("School level").select_option("university")
        op.get_by_role("button", name="Continue").click()
        expect(op.get_by_text("Add at least one course you can mentor")).to_be_visible()
        op.get_by_label("Courses you can mentor").fill("CS162, MTH251")
        op.get_by_role("button", name="Continue").click()
        expect(op).to_have_url(BASE + "/discover")
        assert posted["onboarding"] == {
            "role": "mentor",
            "school_level": "university",
            "display_name": "New Student",
            "next": "/discover",
        }, posted
        assert (
            posted["profile"]["courses"] == ["CS162", "MTH251"]
            and posted["profile"]["published"] is True
        ), posted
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
