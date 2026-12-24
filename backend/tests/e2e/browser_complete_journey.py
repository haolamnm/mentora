"""Complete multi-role E2E journey across all 9 Functional Groups (FG1-FG9).

Runs against ``run_learning_rehearsal.py`` (:8039, isolated DB + test-only AI provider)
and the Next.js production server (:3039). Exercises real API + PostgreSQL persistence
with four independent browser contexts (learner-tri, learner-minh, mentor-hao, admin-demo),
including negative, concurrency/gate recovery, immutability, moderation and 390px checks.

    MENTORA_BROWSER_DATABASE_URL=postgresql://letri@127.0.0.1:5432/mentora_s4_browser_test \
    MENTORA_RESOURCE_DIR=/tmp/mentora-e2e-resources \
        backend/.venv/bin/python backend/tests/e2e/run_learning_rehearsal.py
    uv run --project backend python backend/tests/e2e/browser_complete_journey.py
"""

import os
import tempfile
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

import psycopg
from connections_seed import clear_connections
from playwright.sync_api import Browser, BrowserContext, Page, expect, sync_playwright

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
PDF = b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"
RUN_ID = uuid4().hex[:8]
TOPIC = f"Full FG journey {RUN_ID}"
CRED_EVIDENCE = f"Transcript evidence {RUN_ID}"
RES_TITLE = f"FG9 cheat sheet {RUN_ID}"
CONSENT = "I agree to send the saved notes to Meowtor"
POLL_WAIT = 20_000


def api(page: Page, path: str, method: str = "GET", body: dict | None = None) -> dict:
    return page.evaluate(
        """async ({path, method, body}) => {
            const response = await fetch('/api' + path, {
                method,
                cache: 'no-store',
                credentials: 'same-origin',
                headers: body ? {'Content-Type': 'application/json'} : undefined,
                body: body ? JSON.stringify(body) : undefined,
            });
            const text = await response.text();
            let data;
            try { data = JSON.parse(text); } catch { data = text; }
            return {status: response.status, data};
        }""",
        {"path": path, "method": method, "body": body},
    )


def sign_in_context(
    browser: Browser, account: str, next_path: str, errors: list[str]
) -> tuple[BrowserContext, Page]:
    ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    page.on("pageerror", lambda err: errors.append(f"{account}: {err}"))
    page.goto(BASE + "/login?next=" + quote(next_path, safe=""))
    page.get_by_role("group", name="Local demo accounts").get_by_role(
        "button", name=account
    ).click()
    page.wait_for_url(lambda url: url.startswith(BASE + next_path.split("?")[0]))
    return ctx, page


def draw_stroke(page: Page) -> None:
    box = page.get_by_role("application", name="Whiteboard drawing area").bounding_box()
    assert box, "missing whiteboard"
    page.mouse.move(box["x"] + 25, box["y"] + 25)
    page.mouse.down()
    page.mouse.move(box["x"] + 110, box["y"] + 95, steps=5)
    page.mouse.up()


def main() -> None:
    clear_connections(["learner-tri", "learner-minh"], base=BASE)
    errors: list[str] = []

    with sync_playwright() as pw:
        browser = pw.chromium.launch()

        # FG1: Signed-out landing carries the learner's need through sign-in to /discover.
        tri_ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        tri = tri_ctx.new_page()
        tri.on("pageerror", lambda err: errors.append(f"learner-tri: {err}"))
        tri.goto(BASE + "/")
        tri.get_by_test_id("landing-need").get_by_label("What are you stuck on?").fill(
            TOPIC
        )
        tri.get_by_role("button", name="Find my mentor").click()
        tri.wait_for_url("**/login?next=*")
        tri.get_by_role("group", name="Local demo accounts").get_by_role(
            "button", name="Anh Tri (demo)"
        ).click()
        expect(tri).to_have_url(
            BASE + "/discover?goal=" + quote(TOPIC).replace("%20", "+")
        )
        print("ok  FG1 landing -> login -> discover preserves goal")

        hao_ctx, hao = sign_in_context(
            browser, "Hao Lam (demo)", "/credentials", errors
        )
        minh_ctx, minh = sign_in_context(browser, "Minh Tran (demo)", "/learn", errors)
        admin_ctx, admin = sign_in_context(browser, "Admin (demo)", "/admin", errors)

        # Clear any pending Degree credential from a prior run on the same DB.
        pending_creds = api(admin, "/admin/credentials?status=pending")["data"]["items"]
        for item in pending_creds:
            if item["mentor_id"] == "mentor-hao" and item["kind"] == "degree":
                api(
                    admin,
                    f"/admin/credentials/{item['id']}/decision",
                    "POST",
                    {"outcome": "rejected", "reason": "Cleanup before E2E rerun."},
                )

        # FG1: Mentor credential submission -> Admin approval -> non-admin blocked.
        hao.fill("#credential-evidence", CRED_EVIDENCE)
        hao.click("[data-testid=credential-submit]")
        expect(
            hao.locator("[data-testid=credential-item]").filter(has_text=CRED_EVIDENCE)
        ).to_contain_text("Pending review")
        admin.reload()
        cred_row = admin.locator("[data-testid=admin-item]").filter(
            has_text=CRED_EVIDENCE
        )
        expect(cred_row).to_be_visible()
        cred_row.locator("[data-testid=decision-reason]").fill(
            "Verified transcript for complete E2E check."
        )
        cred_row.locator("[data-testid=decision-approve]").click()
        expect(
            admin.locator("[data-testid=admin-item]").filter(has_text=CRED_EVIDENCE)
        ).to_have_count(0)
        hao.reload()
        expect(
            hao.locator("[data-testid=credential-item]").filter(has_text=CRED_EVIDENCE)
        ).to_contain_text("Approved")
        assert api(tri, "/admin/credentials")["status"] == 403
        print("ok  FG1 credential approval persists and non-admin is refused")

        # Grab one of Hao's open future slots to verify server-side 404 gate.
        hao_slots = api(hao, "/slots")["data"]
        avail_slot = next(s for s in hao_slots if s["state"] == "available")

        # FG2 + FG3: Connection gate (none -> pending -> declined -> re-ask -> accept).
        booking_url = f"/booking?mentor=mentor-hao&course=CS162&topic={quote(TOPIC)}"
        tri.goto(BASE + booking_url)
        gate = tri.get_by_test_id("connect-gate")
        expect(gate).to_have_attribute("data-state", "none")
        expect(gate.get_by_text("Sample", exact=True)).to_have_count(0)
        assert api(tri, "/slots")["data"] == []
        assert api(tri, f"/slots/{avail_slot['id']}/hold", "POST")["status"] == 404

        tri.get_by_role("button", name="Ask to connect with Hao").click()
        expect(gate).to_have_attribute("data-state", "pending")

        hao.goto(BASE + "/connections")
        expect(hao.get_by_test_id("network-badge")).to_have_text("1")
        req = hao.get_by_test_id("incoming-request").filter(has_text="Anh Tri (demo)")
        expect(req).to_be_visible()
        req.get_by_role("button", name="Decline").click()

        tri.reload()
        expect(gate).to_have_attribute("data-state", "declined")
        tri.goto(BASE + "/discover?course=CS162&goal=" + quote(TOPIC))
        pile = tri.get_by_test_id("requests-pile")
        expect(pile).to_contain_text("Not available")
        expect(pile.get_by_role("button")).to_have_count(0)

        tri.goto(BASE + booking_url)
        tri.get_by_role("button", name="Ask Hao again").click()
        expect(gate).to_have_attribute("data-state", "pending")
        hao.reload()
        hao.get_by_test_id("incoming-request").filter(
            has_text="Anh Tri (demo)"
        ).get_by_role("button", name="Accept").click()
        expect(hao.get_by_test_id("connected-learner")).to_contain_text("Anh Tri")
        print("ok  FG2/FG3 decline hides Remove in pile, re-ask + accept opens booking")

        # FG3 edge: Hold slot -> mentor removes connection -> confirm fails & reloads gate.
        tri.reload()
        expect(tri.get_by_test_id("connect-gate")).to_have_count(0)
        tri.locator('[data-testid="slot"][data-state="available"]').first.click()
        expect(tri.get_by_test_id("hold-timer")).to_be_visible()

        hao.get_by_role("button", name="Remove Anh Tri (demo)").click()
        expect(hao.get_by_role("status")).to_contain_text("can no longer book")

        tri.get_by_role("button", name="Confirm booking").click()
        expect(tri.get_by_role("alert")).to_be_visible()
        expect(tri.get_by_test_id("connect-gate")).to_have_attribute(
            "data-state", "none"
        )
        print("ok  FG3 hold-then-remove-connection fails confirm and restores gate")

        # Re-connect, confirm booking, then remove connection: confirmed booking stays!
        tri.get_by_role("button", name="Ask to connect with Hao").click()
        hao.reload()
        hao.get_by_test_id("incoming-request").filter(
            has_text="Anh Tri (demo)"
        ).get_by_role("button", name="Accept").click()

        tri.reload()
        tri.locator('[data-testid="slot"][data-state="available"]').first.click()
        expect(tri.get_by_test_id("hold-timer")).to_be_visible()
        tri.get_by_role("button", name="Confirm booking").click()
        done = tri.get_by_test_id("booking-done")
        expect(done).to_contain_text("booked with Hao Lam (demo)")
        done_href = done.get_by_role("link", name="Open the study room").get_attribute(
            "href"
        )
        assert done_href and "workspace=" in done_href, done_href
        wid = done_href.split("workspace=")[1]
        bookings = api(tri, "/bookings")["data"]
        booking_id = next(b["id"] for b in bookings if b["topic"] == TOPIC)

        hao.get_by_role("button", name="Remove Anh Tri (demo)").click()
        tri.reload()
        expect(tri.get_by_test_id("booking").filter(has_text=TOPIC)).to_contain_text(
            "confirmed"
        )
        other_slots = api(hao, "/slots")["data"]
        still_open = next(s for s in other_slots if s["state"] == "available")
        assert api(tri, f"/slots/{still_open['id']}/hold", "POST")["status"] == 404
        print(
            "ok  FG3 confirmed booking survives connection removal while new holds 404"
        )

        # FG4 + FG5: Study room, pre-session brief, outsider 404, stale conflict, completion.
        tri.goto(BASE + done_href)
        expect(tri.get_by_role("heading", name=TOPIC)).to_be_visible()
        tri.get_by_label("Brief goal").fill("Master AVL rotations")
        tri.get_by_label("Brief stuck points").fill("LR vs RL rotation order")
        tri.get_by_role("button", name="Save brief").click()
        expect(tri.get_by_role("status")).to_have_text("Pre-session brief saved.")

        hao.goto(BASE + done_href)
        expect(hao.get_by_label("Pre-session brief")).to_contain_text(
            "Master AVL rotations"
        )
        expect(hao.get_by_label("Brief goal")).to_have_count(0)

        minh.goto(BASE + done_href)
        expect(minh.get_by_test_id("room-error")).to_contain_text(
            "Workspace not found."
        )

        notes = tri.get_by_label("Shared notes", exact=True)
        notes.fill("# AVL v1\n- height balance")
        draw_stroke(tri)
        tri.get_by_role("button", name="Save", exact=True).click()
        expect(tri.get_by_role("status")).to_have_text("Saved as version 1.")

        expect(hao.get_by_label("Shared notes", exact=True)).to_have_value(
            "# AVL v1\n- height balance", timeout=POLL_WAIT
        )
        hao.get_by_label("Shared notes", exact=True).fill("# AVL v2\n- mentor edit")
        hao.get_by_role("button", name="Save", exact=True).click()
        expect(hao.get_by_role("status")).to_have_text("Saved as version 2.")

        notes.fill("# AVL learner draft\n- conflict test")
        expect(tri.get_by_test_id("newer-version")).to_be_visible(timeout=POLL_WAIT)
        tri.get_by_role("button", name="Save", exact=True).click()
        conflict = tri.get_by_test_id("save-conflict")
        expect(conflict).to_be_visible()
        conflict.get_by_role("button", name="Save mine as v3").click()
        expect(tri.get_by_role("status")).to_have_text("Saved as version 3.")

        tri.get_by_role("button", name="End session").click()
        tri.get_by_test_id("confirm-complete").get_by_role(
            "button", name="End session"
        ).click()
        expect(tri).to_have_url(BASE + f"/post-session?workspace={wid}")
        expect(tri.get_by_test_id("wrap-state")).to_contain_text("Completed")

        # Post-completion immutability: brief edit & booking cancel must both return 409.
        brief_after = api(
            tri,
            f"/bookings/{booking_id}/brief",
            "PUT",
            {"goal": "Late edit", "background": "", "stuck_points": ""},
        )
        assert brief_after["status"] == 409, brief_after
        assert brief_after["data"]["detail"]["code"] == "workspace_completed", (
            brief_after
        )
        assert api(tri, f"/bookings/{booking_id}/cancel", "POST")["status"] == 409
        print(
            "ok  FG4/FG5 brief, outsider 404, stale conflict, and post-completion locks"
        )

        # FG6: Two-party consent and deterministic AI revision persistence.
        gen = tri.get_by_role("button", name="Generate revision", exact=True)
        expect(gen).to_be_disabled()
        tri.get_by_label(CONSENT).check()
        expect(tri.get_by_test_id("consents")).to_contain_text("You agreed")
        expect(gen).to_be_disabled()

        hao.goto(BASE + f"/post-session?workspace={wid}")
        hao.get_by_label(CONSENT).check()
        expect(hao.get_by_role("status")).to_contain_text("You agreed")

        tri.reload()
        expect(gen).to_be_enabled()
        gen.click()
        rev = tri.get_by_test_id("revision")
        expect(rev).to_contain_text("From saved notes v3")
        tri.get_by_test_id("flashcard").click()
        expect(tri.get_by_test_id("flashcard")).to_contain_text("Answer")
        tri.reload()
        expect(tri.get_by_test_id("revision")).to_be_visible()
        print("ok  FG6 two-party consent, revision generation, and reload persistence")

        # FG7 + FG8: Review submission, duplicate 409, outsider 404, and scoped progress.
        tri.get_by_test_id("rate-session").get_by_role(
            "link", name="Rate this session"
        ).click()
        expect(tri).to_have_url(BASE + f"/reviews?booking={booking_id}")
        item = tri.get_by_test_id("review-item").filter(has_text=TOPIC)
        for label, val in (("Clarity", 5), ("Patience", 4), ("Punctuality", 5)):
            item.get_by_label(f"{label} {val} of 5").check()
        item.get_by_label("Review comment").fill("Super clear walkthrough.")
        item.get_by_role("button", name="Submit review").click()
        expect(tri.get_by_test_id("review-done")).to_contain_text("clarity 5")

        dup_rev = api(
            tri,
            f"/bookings/{booking_id}/reviews",
            "POST",
            {"clarity_rating": 5, "patience_rating": 5, "punctuality_rating": 5},
        )
        assert dup_rev["status"] == 409, dup_rev
        outsider_rev = api(
            minh,
            f"/bookings/{booking_id}/reviews",
            "POST",
            {"clarity_rating": 5, "patience_rating": 5, "punctuality_rating": 5},
        )
        assert outsider_rev["status"] == 404, outsider_rev

        tri.goto(BASE + "/progress")
        expect(tri.get_by_test_id("topics")).to_contain_text(TOPIC)
        assert int(tri.get_by_test_id("stat-sessions").inner_text()) >= 1
        assert api(minh, "/progress")["data"]["completed_sessions"] == 0
        print("ok  FG7/FG8 review uniqueness, outsider 404, and scoped progress")

        # FG9: Resources upload, download, report, hide/restore, and removed immutability.
        pdf_path = Path(tempfile.mkdtemp(prefix="mentora-fg9-")) / "avl-guide.pdf"
        pdf_path.write_bytes(PDF)
        hao.goto(BASE + "/resources")
        hao.select_option("#resource-course", "cs162")
        hao.fill("#resource-title", RES_TITLE)
        hao.fill("#resource-topic", "AVL rotations")
        hao.fill("#resource-week", "5")
        hao.set_input_files("#resource-file", str(pdf_path))
        hao.get_by_role("button", name="Upload resource").click()
        expect(hao.get_by_text(RES_TITLE)).to_be_visible()

        res_list = api(tri, "/resources")["data"]["items"]
        resource = next(r for r in res_list if r["title"] == RES_TITLE)
        assert "storage_key" not in resource
        rid = resource["id"]
        assert (
            tri_ctx.request.get(BASE + f"/api/resources/{rid}/download").status == 200
        )
        assert (
            tri_ctx.request.post(
                BASE + "/api/resources",
                multipart={
                    "course_code": "cs162",
                    "title": "Learner upload",
                    "file": {
                        "name": "a.pdf",
                        "mimeType": "application/pdf",
                        "buffer": PDF,
                    },
                },
            ).status
            == 403
        )

        tri.goto(BASE + "/resources")
        card = tri.locator("li").filter(has_text=RES_TITLE).first
        card.get_by_role("button", name="Report").click()
        card.get_by_label("Why is this file a problem?").fill("Broken link on page 2.")
        card.get_by_role("button", name="Submit report").click()
        expect(tri.get_by_role("status")).to_be_visible()

        admin.goto(BASE + "/admin/resources?tab=reports")
        report_row = admin.locator("[data-testid=report-row]").filter(
            has_text=RES_TITLE
        )
        expect(report_row).to_be_visible()
        report_row.get_by_placeholder("Why this decision?").fill("Hiding for review.")
        report_row.get_by_role("button", name="Hide resource").click()
        expect(
            admin.locator("[data-testid=report-row]").filter(has_text=RES_TITLE)
        ).to_have_count(0)
        assert (
            tri_ctx.request.get(BASE + f"/api/resources/{rid}/download").status == 404
        )

        restored = api(
            admin,
            f"/resources/{rid}/moderation",
            "POST",
            {"action": "restore", "reason": "Verified valid."},
        )
        assert restored["status"] == 200 and restored["data"]["status"] == "active"
        assert (
            tri_ctx.request.get(BASE + f"/api/resources/{rid}/download").status == 200
        )

        hao.reload()
        hao.once("dialog", lambda d: d.accept())
        hao.locator("li").filter(has_text=RES_TITLE).first.get_by_role(
            "button", name="Remove"
        ).click()
        expect(hao.get_by_role("status")).to_be_visible()

        resurrect = api(
            admin,
            f"/resources/{rid}/moderation",
            "POST",
            {"action": "restore", "reason": "Try resurrect"},
        )
        assert resurrect["status"] == 409, resurrect
        assert resurrect["data"]["detail"]["code"] == "resource_removed", resurrect
        assert (
            tri_ctx.request.get(BASE + f"/api/resources/{rid}/download").status == 404
        )
        print("ok  FG9 upload, download, report/hide/restore, remove irreversibility")

        # 390px mobile overflow sweep on core connected screens.
        for page, path in (
            (tri, "/connections"),
            (tri, "/booking"),
            (tri, "/progress"),
            (hao, "/resources"),
            (admin, "/admin"),
        ):
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(BASE + path)
            page.wait_for_load_state("load")
            page.locator("h1").first.wait_for(state="attached", timeout=8000)
            assert page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"
            ), f"390px overflow on {path}"
        print("ok  390px mobile responsive checks")

        assert not errors, errors
        browser.close()

    if db_url := os.getenv("MENTORA_E2E_DATABASE_URL"):
        with psycopg.connect(db_url) as conn:
            conn.execute(
                "UPDATE slots SET held_by=NULL, held_until=NULL WHERE held_by='learner-tri'"
            )

    print("PASS browser_complete_journey")


if __name__ == "__main__":
    main()
