"""S4-19: real-browser discovery-to-booking journey.

Run only against the explicit test server (isolated database) and the real Next
server. Two independent browser contexts represent two learners. Both are already
connected with Hao (spec 007: booking opens after the mentor accepts), seeded with
connections_seed until the connections API exists.
"""

from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from connections_seed import accept_connections
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs/test/evidence/S4-19"
BASE = "http://127.0.0.1:3039"
PAIRS = [("learner-tri", "mentor-hao"), ("learner-minh", "mentor-hao")]


def sign_in(page, account, path):
    page.goto(BASE + "/login?next=" + quote(path, safe=""))
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(lambda url: url.startswith(BASE + path.split("?")[0]))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    topic = "Discovery booking " + uuid4().hex[:8]
    errors = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        learner_ctx = browser.new_context(viewport={"width": 1440, "height": 1050})
        other_ctx = browser.new_context(viewport={"width": 1280, "height": 1000})
        accept_connections(learner_ctx, PAIRS)
        accept_connections(other_ctx, PAIRS)
        learner_ctx.tracing.start(screenshots=True, snapshots=True, sources=True)
        other_ctx.tracing.start(screenshots=True, snapshots=True, sources=True)
        page = learner_ctx.new_page()
        other = other_ctx.new_page()
        page.on("pageerror", lambda error: errors.append("learner: " + str(error)))
        other.on("pageerror", lambda error: errors.append("second: " + str(error)))

        try:
            sign_in(page, "Anh Tri (demo)", "/discover?course=CS162&goal=AVL+rotations")
            expect(page.get_by_test_id("mentor-tile").first).to_contain_text(
                "Hao Lam (demo)"
            )
            page.screenshot(path=str(OUT / "01-discovered.png"), full_page=True)

            page.get_by_role("link", name="Book a time with Hao Lam (demo)").click()
            expect(page).to_have_url(
                BASE + "/booking?mentor=mentor-hao&course=CS162&topic=AVL+rotations"
            )
            slot = page.locator('[data-testid="slot"][data-state="available"]').first
            slot.click()
            expect(page.get_by_role("status")).to_contain_text("held for you")
            page.screenshot(path=str(OUT / "02-held.png"), full_page=True)

            held = page.evaluate(
                """async () => {
                    const response = await fetch('/api/slots', {cache: 'no-store'});
                    if (!response.ok) throw new Error('slots ' + response.status);
                    const rows = await response.json();
                    return rows.find((row) => row.state === 'held_by_you');
                }"""
            )
            assert held, "the first learner has no held slot"
            slot_id = held["id"]

            # A second learner cannot take the held slot.
            sign_in(other, "Minh Tran (demo)", "/booking?mentor=mentor-hao")
            expect(
                other.locator('[data-testid="slot"][data-state="held"]')
            ).to_have_count(1)
            held_row = other.evaluate(
                """async (id) => {
                    const response = await fetch('/api/slots', {cache: 'no-store'});
                    const rows = await response.json();
                    return rows.find((row) => row.id === id);
                }""",
                slot_id,
            )
            assert held_row["state"] == "held", held_row

            denied_hold = other.evaluate(
                """async (id) => {
                    const response = await fetch(`/api/slots/${id}/hold`, {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                    });
                    return {status: response.status, body: await response.text()};
                }""",
                slot_id,
            )
            assert denied_hold["status"] == 409, denied_hold
            other.screenshot(
                path=str(OUT / "03-second-learner-denied.png"), full_page=True
            )

            page.get_by_label("Session topic", exact=True).fill(topic)
            page.get_by_label("Questions for your mentor").fill(
                "Explain left-right and right-left rotations."
            )
            expect(page.get_by_role("button", name="Confirm booking")).to_be_enabled()
            page.get_by_role("button", name="Confirm booking").click()
            expect(page.get_by_role("status")).to_contain_text("Booking confirmed")
            page.screenshot(path=str(OUT / "04-confirmed.png"), full_page=True)

            page.reload()
            booking = page.get_by_test_id("booking").filter(has_text=topic).last
            expect(booking).to_be_visible()
            expect(booking).to_contain_text("confirmed")
            page.screenshot(
                path=str(OUT / "05-persisted-after-reload.png"), full_page=True
            )

            # The same slot is now booked and still cannot be taken.
            other.reload()
            booked_row = other.evaluate(
                """async (id) => {
                    const response = await fetch('/api/slots', {cache: 'no-store'});
                    const rows = await response.json();
                    return rows.find((row) => row.id === id);
                }""",
                slot_id,
            )
            assert booked_row["state"] == "booked", booked_row

            denied_confirm = other.evaluate(
                """async (id) => {
                    const response = await fetch('/api/bookings', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({slot_id: id, topic: 'Steal booked slot'}),
                    });
                    return {status: response.status, body: await response.text()};
                }""",
                slot_id,
            )
            assert denied_confirm["status"] == 409, denied_confirm
            other.screenshot(
                path=str(OUT / "06-second-learner-blocked-booked.png"), full_page=True
            )

            assert not errors, errors
        except Exception:
            page.screenshot(path=str(OUT / "failure-learner.png"), full_page=True)
            other.screenshot(path=str(OUT / "failure-second.png"), full_page=True)
            (OUT / "failure-learner.html").write_text(page.content())
            (OUT / "failure-second.html").write_text(other.content())
            learner_ctx.tracing.stop(path=str(OUT / "failure-learner-trace.zip"))
            other_ctx.tracing.stop(path=str(OUT / "failure-second-trace.zip"))
            raise
        else:
            learner_ctx.tracing.stop()
            other_ctx.tracing.stop()
        finally:
            browser.close()

    print(
        "PASS: learner discovery -> published mentor -> hold -> confirmation -> "
        "reload persistence; second learner denied on held and booked slot."
    )


if __name__ == "__main__":
    main()
