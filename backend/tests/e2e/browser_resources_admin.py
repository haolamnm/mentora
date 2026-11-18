"""SCRUM-91 / SCRUM-101: browser journeys for credentials, resources and moderation.

Drives the real UI as three separate browser sessions (mentor, learner, admin) and
checks the persisted result through the API after a reload. Needs API :8039
(MENTORA_DEMO_AUTH=1) and the production web server :3039 on a *fresh disposable*
database, never ``mentora_s4``:

    MENTORA_RESOURCE_DIR=/tmp/mentora-e2e-resources \\
    DATABASE_URL=postgresql://postgres@127.0.0.1:55440/mentora_s4_browser_test \\
        uv run uvicorn mentora.main:app --port 8039
    cd frontend && bun run start -- -p 3039
    cd backend && uv run python tests/e2e/browser_resources_admin.py

Exit 0 only if every journey passed; any failure prints the journey and exits 1.
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs/test/evidence/S4-39"
BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
PDF = b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"
COURSE = "cs500"
TITLE = "E2E graph algorithms cheat sheet"
EVIDENCE_OK = "Teaching assistant letter for CS500, signed by the course lecturer."
EVIDENCE_NO = "Self-declared tutoring experience without any document."
results: list[dict] = []
RESOURCE: dict = {}


def journey(name):
    def wrap(fn):
        def run(*args, **kwargs):
            try:
                detail = fn(*args, **kwargs)
                results.append({"journey": name, "passed": True, "detail": detail})
                print(f"PASS  {name}")
            except Exception as exc:  # noqa: BLE001 - recorded, then exit non-zero
                results.append(
                    {
                        "journey": name,
                        "passed": False,
                        "error": f"{type(exc).__name__}: {exc}"[:900],
                    }
                )
                print(f"FAIL  {name}: {type(exc).__name__}: {str(exc)[:400]}")

        return run

    return wrap


def session(browser, user_id):
    """A fresh browser context signed in as ``user_id`` (cookies shared with its page)."""
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    login = context.request.post(BASE + "/api/demo/login", data={"user_id": user_id})
    assert login.status == 200, f"login {user_id}: {login.status}"
    return context, context.new_page()


def get_json(context, path):
    response = context.request.get(BASE + path)
    return response.status, (response.json() if response.ok else None)


@journey("setup: administrator creates the course catalogue entry")
def setup_catalogue(admin_ctx):
    response = admin_ctx.request.post(
        BASE + "/api/resources/catalogue",
        data={"code": COURSE, "name": "Graph Algorithms", "level": "university"},
    )
    assert response.status in (201, 409), response.status
    return {"status": response.status}


@journey("credentials: mentor submits, admin approves, status persists")
def credentials_approve(browser, mentor_ctx, mentor, admin_ctx, admin):
    mentor.goto(BASE + "/credentials")
    mentor.fill("#credential-evidence", EVIDENCE_OK)
    mentor.click("[data-testid=credential-submit]")
    item = mentor.locator("[data-testid=credential-item]").filter(has_text=EVIDENCE_OK)
    expect(item).to_be_visible()
    expect(item).to_contain_text("ending", timeout=5000)  # Pending

    admin.goto(BASE + "/admin")
    row = admin.locator("[data-testid=admin-item]").filter(has_text=EVIDENCE_OK)
    expect(row).to_be_visible()
    row.locator("[data-testid=decision-reason]").fill(
        "Checked the letter with the lecturer."
    )
    row.locator("[data-testid=decision-approve]").click()
    expect(
        admin.locator("[data-testid=admin-item]").filter(has_text=EVIDENCE_OK)
    ).to_have_count(0)

    mentor.reload()
    expect(
        mentor.locator("[data-testid=credential-item]").filter(has_text=EVIDENCE_OK)
    ).to_contain_text("pproved")
    status, body = get_json(mentor_ctx, "/api/mentors/me/credentials")
    states = [c["status"] for c in body["items"] if EVIDENCE_OK in c["evidence"]]
    assert status == 200 and states == ["approved"], (status, states)
    return {"mentor_credential_states": states}


@journey("credentials: rejection reason is visible to the mentor and persists")
def credentials_reject(mentor_ctx, mentor, admin):
    mentor.goto(BASE + "/credentials")
    mentor.fill("#credential-evidence", EVIDENCE_NO)
    mentor.click("[data-testid=credential-submit]")
    expect(
        mentor.locator("[data-testid=credential-item]").filter(has_text=EVIDENCE_NO)
    ).to_be_visible()

    admin.goto(BASE + "/admin")
    row = admin.locator("[data-testid=admin-item]").filter(has_text=EVIDENCE_NO)
    expect(row).to_be_visible()
    # Too-short reason is refused client-side.
    row.locator("[data-testid=decision-reject]").click()
    expect(row.get_by_role("alert")).to_be_visible()
    row.locator("[data-testid=decision-reason]").fill("No document supplied.")
    row.locator("[data-testid=decision-reject]").click()
    expect(
        admin.locator("[data-testid=admin-item]").filter(has_text=EVIDENCE_NO)
    ).to_have_count(0)

    mentor.reload()
    item = mentor.locator("[data-testid=credential-item]").filter(has_text=EVIDENCE_NO)
    expect(item).to_contain_text("No document supplied.")
    return {"reason_shown": True}


@journey("credentials: a learner cannot reach the admin queue")
def credentials_denied(learner_ctx, learner):
    learner.goto(BASE + "/admin")
    expect(learner.get_by_test_id("admin-unavailable")).to_be_visible()
    expect(learner.get_by_text("This area is for administrators")).to_be_visible()
    status, _ = get_json(learner_ctx, "/api/admin/credentials")
    assert status in (403, 404), status
    return {"api_status": status}


@journey("resources: mentor uploads a PDF, learner sees and downloads it")
def resources_upload_download(mentor_ctx, mentor, learner_ctx, learner):
    pdf = Path(tempfile.mkdtemp(prefix="mentora-e2e-")) / "graph-notes.pdf"
    pdf.write_bytes(PDF)
    mentor.goto(BASE + "/resources")
    mentor.select_option("#resource-course", COURSE)
    mentor.fill("#resource-title", TITLE)
    mentor.fill("#resource-topic", "Shortest paths")
    mentor.fill("#resource-week", "4")
    mentor.set_input_files("#resource-file", str(pdf))
    mentor.get_by_role("button", name="Upload resource").click()
    expect(mentor.get_by_text(TITLE)).to_be_visible()
    mentor.reload()
    expect(mentor.get_by_text(TITLE)).to_be_visible()

    learner.goto(BASE + "/resources")
    expect(learner.get_by_text(TITLE)).to_be_visible()
    status, body = get_json(learner_ctx, "/api/resources")
    resource = next(r for r in body["items"] if r["title"] == TITLE)
    assert "storage_key" not in resource
    RESOURCE["id"] = resource["id"]
    download = learner_ctx.request.get(
        BASE + f"/api/resources/{resource['id']}/download"
    )
    assert download.status == 200 and download.body() == PDF
    assert "pdf" in download.headers["content-type"]
    return {"resource_id": resource["id"], "bytes": len(PDF)}


@journey("resources: a learner cannot upload; non-PDF is rejected for the mentor")
def resources_validation(mentor_ctx, learner_ctx):
    files = {
        "file": {"name": "notes.pdf", "mimeType": "application/pdf", "buffer": PDF}
    }
    form = {"course_code": COURSE, "title": "Learner upload"}
    learner = learner_ctx.request.post(
        BASE + "/api/resources", multipart={**form, **files}
    )
    assert learner.status == 403, learner.status
    bad = mentor_ctx.request.post(
        BASE + "/api/resources",
        multipart={
            **form,
            "file": {
                "name": "notes.pdf",
                "mimeType": "application/pdf",
                "buffer": b"not a pdf",
            },
        },
    )
    assert bad.status in (400, 413, 415, 422), bad.status
    return {"learner_upload": learner.status, "fake_pdf": bad.status}


@journey("moderation: learner reports, admin hides, download is blocked")
def moderation(learner_ctx, learner, admin_ctx, admin):
    learner.goto(BASE + "/resources")
    card = learner.locator("li").filter(has_text=TITLE).first
    card.get_by_role("button", name="Report").click()
    card.get_by_label("Why is this file a problem?").fill(
        "Contains incorrect pseudocode."
    )
    card.get_by_role("button", name="Submit report").click()
    expect(learner.get_by_role("status")).to_be_visible()

    admin.goto(BASE + "/admin/resources")
    admin.get_by_role("navigation", name="Administration sections").get_by_role(
        "link", name=re.compile(r"^Reports & resources")
    ).click()
    report = admin.locator("[data-testid=report-row]").filter(has_text=TITLE)
    expect(report).to_be_visible()
    report.get_by_placeholder("Why this decision?").fill(
        "Confirmed: pseudocode is wrong."
    )
    report.get_by_role("button", name="Hide resource").click()
    expect(
        admin.locator("[data-testid=report-row]").filter(has_text=TITLE)
    ).to_have_count(0)

    # A hidden resource disappears from learners but stays visible to its owner.
    status, body = get_json(learner_ctx, "/api/resources")
    assert status == 200 and all(r["title"] != TITLE for r in body["items"]), body
    blocked = learner_ctx.request.get(
        BASE + f"/api/resources/{RESOURCE['id']}/download"
    )
    assert blocked.status in (403, 404, 410), blocked.status
    learner.reload()
    expect(learner.get_by_text(TITLE)).to_have_count(0)
    return {"learner_download_status": blocked.status, "learner_sees_resource": False}


@journey("resources: owner removes their own upload")
def owner_removes(mentor_ctx, mentor):
    mentor.goto(BASE + "/resources")
    card = mentor.locator("li").filter(has_text=TITLE).first
    expect(
        card.get_by_text("Hidden by an administrator")
    ).to_be_visible()  # owner still sees it
    mentor.once("dialog", lambda dialog: dialog.accept())  # Remove asks window.confirm
    card.get_by_role("button", name="Remove").click()
    expect(mentor.get_by_role("status")).to_be_visible()
    mentor.reload()
    status, body = get_json(mentor_ctx, "/api/resources")
    rows = [r for r in body["items"] if r["title"] == TITLE]
    assert all(r["status"] == "removed" for r in rows), rows
    return {"states": [r["status"] for r in rows]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        mentor_ctx, mentor = session(browser, "mentor-hao")
        learner_ctx, learner = session(browser, "learner-tri")
        admin_ctx, admin = session(browser, "admin-demo")

        setup_catalogue(admin_ctx)
        credentials_approve(browser, mentor_ctx, mentor, admin_ctx, admin)
        credentials_reject(mentor_ctx, mentor, admin)
        credentials_denied(learner_ctx, learner)
        resources_upload_download(mentor_ctx, mentor, learner_ctx, learner)
        resources_validation(mentor_ctx, learner_ctx)
        moderation(learner_ctx, learner, admin_ctx, admin)
        owner_removes(mentor_ctx, mentor)

        admin.goto(BASE + "/admin")
        admin.screenshot(path=str(OUT / "admin-credentials.png"), full_page=True)
        learner.goto(BASE + "/resources")
        learner.screenshot(path=str(OUT / "resources-learner.png"), full_page=True)
        browser.close()

    (OUT / "resources-admin.json").write_text(json.dumps(results, indent=2))
    failed = [r for r in results if not r["passed"]]
    print(f"{len(results) - len(failed)}/{len(results)} journeys passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
