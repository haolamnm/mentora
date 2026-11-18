"""Real-browser check for S4-13 (SCRUM-65) and S4-14 (SCRUM-66): discovery → booking.

Needs API :8039 (MENTORA_DEMO_AUTH=1) and the production web server :3039 pointed at a
disposable database, never the demo database:

    MENTORA_E2E_DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4_browser_test \
        uv run --project backend python backend/tests/e2e/browser_booking_flow.py

Everything goes through the real API and database. The only shortcut is that the
hold-expiry step shortens a hold in the test database instead of waiting 10 minutes.
"""

import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

import psycopg
from connections_seed import accept_connections
from playwright.sync_api import Browser, Page, expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
DB = os.environ["MENTORA_E2E_DATABASE_URL"]
assert not DB.rstrip("/").endswith("/mentora_s4"), "Use a disposable database."
OUT = Path(
    os.getenv(
        "MENTORA_E2E_OUT",
        Path(__file__).resolve().parents[3] / "docs/pa4-implementation/screenshots",
    )
)
OUT.mkdir(parents=True, exist_ok=True)
TOPIC = "AVL rotations before my exam"
QUIET = "e2e-quiet-mentor"


def seed():
    """Fresh open slots for Hao and a published mentor with no open times."""
    start = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    with psycopg.connect(DB) as conn:
        conn.execute(
            "INSERT INTO users VALUES (%s,'Quiet Mentor (e2e)','mentor') ON CONFLICT DO NOTHING",
            (QUIET,),
        )
        conn.execute(
            """INSERT INTO mentor_profiles(user_id,bio,courses,subjects,school_level,published)
            VALUES (%s,'Synthetic mentor without open times.',%s,%s,'university',true)
            ON CONFLICT (user_id) DO NOTHING""",
            (QUIET, ["cs162"], ["computer science"]),
        )
        for days in (3, 4):
            begin = start + timedelta(days=days, hours=5)
            conn.execute(
                """INSERT INTO slots(id,mentor_id,starts_at,ends_at)
                SELECT gen_random_uuid()::text,'mentor-hao',%s,%s
                WHERE NOT EXISTS (SELECT 1 FROM slots WHERE mentor_id='mentor-hao'
                  AND tstzrange(starts_at,ends_at) && tstzrange(%s,%s))""",
                (
                    begin,
                    begin + timedelta(minutes=90),
                    begin,
                    begin + timedelta(minutes=90),
                ),
            )


def signed_in(browser: Browser, account: str, path: str, errors: list) -> Page:
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    # Spec 008: both demo learners are connected with Hao; the quiet mentor is not.
    accept_connections(
        context, [("learner-tri", "mentor-hao"), ("learner-minh", "mentor-hao")]
    )
    page = context.new_page()
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto(BASE + "/login?next=" + quote(path, safe=""))
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(lambda url: url.startswith(BASE + path.split("?")[0]))
    return page


def cleanup():
    """Remove the quiet mentor so other browser checks see their usual mentor counts."""
    with psycopg.connect(DB) as conn:
        conn.execute("DELETE FROM mentor_profiles WHERE user_id=%s", (QUIET,))
        conn.execute("DELETE FROM users WHERE id=%s", (QUIET,))
        # The slot step 8 publishes, so a rerun can publish the same time again.
        conn.execute(
            """DELETE FROM slots s WHERE mentor_id='mentor-hao' AND starts_at>now()+interval '8 days'
            AND NOT EXISTS (SELECT 1 FROM bookings b WHERE b.slot_id=s.id)"""
        )


def main():
    seed()
    try:
        run()
    finally:
        cleanup()


def run():
    errors: list[str] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        path = "/booking?mentor=mentor-hao&course=CS162&topic=" + TOPIC.replace(
            " ", "+"
        )
        tri = signed_in(browser, "Anh Tri (demo)", path, errors)

        # 1. Discovery context: chosen mentor, course and the learner's own words.
        context = tri.get_by_test_id("mentor-context")
        expect(context).to_contain_text("Hao Lam (demo)")
        expect(context).to_contain_text("For CS162")
        expect(context.get_by_role("link", name="View profile")).to_have_attribute(
            "href", "/mentors/mentor-hao"
        )
        expect(tri.get_by_label("Session topic", exact=True)).to_have_value(TOPIC)
        slots = tri.get_by_test_id("slot")
        expect(slots.first).to_be_visible()
        assert "Hao" not in (slots.first.text_content() or ""), (
            "focused view should not repeat the mentor"
        )
        tri.get_by_role("button", name="Show all my mentors").click()
        tri.get_by_role("button", name="Only Hao Lam").click()
        print("ok  mentor context, course and topic carried from discovery")

        # 2. Hold, then refresh: the hold and its server-timed countdown survive.
        open_slot = tri.locator('[data-testid="slot"][data-state="available"]').first
        label = open_slot.get_attribute("aria-label") or ""
        open_slot.click()
        expect(tri.get_by_role("status")).to_contain_text("held for you")
        timer = tri.get_by_test_id("hold-timer")
        expect(timer).to_be_visible()
        assert timer.text_content().startswith(("9:", "10:")), timer.text_content()
        tri.screenshot(
            path=str(OUT / "booking-from-discovery-held.png"), full_page=True
        )
        tri.reload()
        expect(tri.get_by_test_id("hold-timer")).to_be_visible()
        held_id = tri.locator('[data-testid="slot"][data-state="held_by_you"]').first
        expect(held_id).to_have_attribute("aria-pressed", "true")
        print("ok  hold survives refresh with server-timed countdown")

        # 3. A second learner sees the time as taken and cannot hold it.
        minh = signed_in(
            browser, "Minh Tran (demo)", "/booking?mentor=mentor-hao", errors
        )
        taken = minh.locator(
            f'[data-testid="slot"][aria-label^="{label.split(", ")[0]}, {label.split(", ")[1]}"]'
        )
        expect(taken).to_have_attribute("data-state", "held")
        expect(taken).to_be_disabled()
        print("ok  second learner sees the held time as taken")

        # 4. Hold expiry (shortened in the test DB): draft kept, hold again.
        tri.get_by_label("Questions for your mentor").fill("Left-right case, please.")
        with psycopg.connect(DB) as conn:
            conn.execute(
                "UPDATE slots SET held_until=now()+interval '2 seconds' WHERE held_by='learner-tri' AND held_until>now()"
            )
        # The page polls every 10 s; the shortened hold then runs out on screen.
        expect(tri.get_by_test_id("hold-expired")).to_be_visible(timeout=15_000)
        expect(tri.get_by_role("button", name="Confirm booking")).to_be_disabled()
        expect(tri.get_by_label("Session topic", exact=True)).to_have_value(TOPIC)
        expect(tri.get_by_label("Questions for your mentor")).to_have_value(
            "Left-right case, please."
        )
        tri.get_by_role("button", name="Hold this time again").click()
        expect(tri.get_by_test_id("hold-timer")).to_be_visible()
        print("ok  expired hold blocks confirm, keeps the draft, can be held again")

        # 5. Confirm: workspace link and calendar; the other learner sees it booked.
        tri.get_by_role("button", name="Confirm booking").click()
        done = tri.get_by_test_id("booking-done")
        expect(done).to_contain_text("booked with Hao Lam (demo)")
        expect(done.get_by_role("link", name="Open the study room")).to_have_attribute(
            "href", re.compile(r"^/study-room\?workspace=.+")
        )
        tri.screenshot(
            path=str(OUT / "booking-from-discovery-done.png"), full_page=True
        )
        minh.reload()
        expect(taken).to_have_attribute("data-state", "booked")
        print("ok  confirmed; workspace link; other learner sees booked")

        # 6. Cancel frees the time and keeps the booking in history.
        row = tri.get_by_test_id("booking").filter(has_text=TOPIC).first
        row.get_by_role("button", name="Cancel booking").click()
        row.get_by_role("button", name="Yes, cancel").click()
        expect(tri.get_by_role("status")).to_contain_text("Booking cancelled")
        history = tri.get_by_test_id("booking-history")
        history.locator("summary").click()
        expect(
            history.get_by_test_id("booking").filter(has_text=TOPIC).first
        ).to_contain_text("cancelled")
        minh.reload()
        expect(taken).to_have_attribute("data-state", "available")
        print("ok  cancel frees the time for others and stays in history")

        # 7. Not connected: times and the booking form stay hidden; removed profile.
        tri.goto(BASE + f"/booking?mentor={QUIET}")
        gate = tri.get_by_test_id("connect-gate")
        expect(gate).to_contain_text("Connect with Quiet Mentor first")
        expect(tri.get_by_test_id("slot")).to_have_count(0)
        expect(tri.get_by_role("button", name="Confirm booking")).to_have_count(0)
        tri.goto(BASE + "/booking?mentor=no-such-mentor")
        expect(tri.get_by_test_id("mentor-missing")).to_contain_text(
            "no longer available"
        )
        expect(tri.get_by_test_id("slot").first).to_be_visible()
        tri.screenshot(path=str(OUT / "booking-mentor-missing.png"), full_page=True)
        print("ok  unconnected mentor is gated; removed profile recovers visibly")

        # 8. Mentor publishes a 90-minute slot with the duration control.
        hao = signed_in(browser, "Hao Lam (demo)", "/booking", errors)
        when = (datetime.now(timezone.utc) + timedelta(days=9)).astimezone(
            timezone(timedelta(hours=7))
        )
        hao.get_by_label("Start (Vietnam time)").fill(when.strftime("%Y-%m-%dT%H:00"))
        hao.get_by_label("Length").select_option("90")
        hao.get_by_role("button", name="Publish 90-minute slot").click()
        expect(hao.get_by_role("status")).to_contain_text(
            "Published a 90-minute session"
        )
        expect(
            hao.locator('[data-testid="slot"][aria-label*="90 minutes"]').first
        ).to_be_visible()
        print("ok  mentor publishes with a chosen length")

        # 8b. When2meet-style: the mentor paints an hour on the week grid and
        # publishes it as two 30-minute sessions (next week, so cleanup removes them).
        grid = hao.get_by_test_id("week-grid")
        grid.get_by_role("button", name="Next week").click()
        column = grid.get_by_role("group").last
        # Synchronous scroll so the measured box matches where the mouse lands.
        column.evaluate(
            "e => { e.scrollIntoView({block: 'start'}); scrollBy(0, -120); }"
        )
        box = column.bounding_box()
        assert box, "no day column"
        x = box["x"] + box["width"] / 2
        hao.mouse.move(x, box["y"] + 6)
        hao.mouse.down()
        hao.mouse.move(x, box["y"] + 20, steps=4)
        hao.mouse.move(x, box["y"] + 32, steps=4)
        hao.mouse.up()
        painted = hao.get_by_test_id("painted")
        expect(painted).to_contain_text("60 minutes painted")
        painted.get_by_label("Each session").select_option("30")
        hao.screenshot(path=str(OUT / "booking-mentor-paint.png"), full_page=True)
        painted.get_by_role("button", name="Publish 2 × 30-minute sessions").click()
        expect(hao.get_by_role("status")).to_contain_text("Published 2 sessions")
        expect(column.locator('[data-testid="slot"]')).to_have_count(2)
        print("ok  mentor paints a range on the week grid and publishes it")

        # 9. Mobile: no horizontal overflow.
        tri.set_viewport_size({"width": 390, "height": 844})
        tri.goto(BASE + path)
        expect(tri.get_by_test_id("mentor-context")).to_be_visible()
        assert tri.evaluate(
            "document.documentElement.scrollWidth <= window.innerWidth"
        ), "mobile overflow"
        tri.screenshot(
            path=str(OUT / "booking-from-discovery-mobile.png"), full_page=True
        )
        print("ok  390px mobile")

        assert not errors, errors
        browser.close()
    print("PASS browser_booking_flow")


if __name__ == "__main__":
    main()
