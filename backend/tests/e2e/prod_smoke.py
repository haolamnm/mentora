"""Read-only smoke against the deployed production URL.

    uv run --project backend python backend/tests/e2e/prod_smoke.py

Requires Playwright browsers (``uv run --project backend playwright install chromium``)
and a reachable production deployment. This script never imports the app, never
connects to a database and never writes application data: it only reads endpoints and
performs a demo login when the deployment reports ``demo_enabled``. A foreign-Origin
write attempt is made with a throwaway request context and must be rejected.

Set ``MENTORA_PROD_URL`` to test another deployment and ``MENTORA_PROD_SMOKE_OUT`` to
choose where screenshots go. This is a smoke check, not a substitute for ``pytest``;
never point the test suite at production.
"""

import json
import os
import pathlib
import tempfile

from playwright.sync_api import expect, sync_playwright

BASE = os.getenv("MENTORA_PROD_URL", "https://mentora-vn.vercel.app").rstrip("/")
OUT = pathlib.Path(
    os.getenv(
        "MENTORA_PROD_SMOKE_OUT",
        pathlib.Path(tempfile.gettempdir()) / "mentora-prod-smoke",
    )
)
OUT.mkdir(parents=True, exist_ok=True)
facts: dict = {"base": BASE}

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1360, "height": 900})
    page = ctx.new_page()
    page_errors: list[str] = []
    page.on("pageerror", lambda exc: page_errors.append(str(exc)))

    health = ctx.request.get(f"{BASE}/api/health")
    assert health.status == 200, health.text()
    assert health.json().get("status") == "ok", health.text()
    config = ctx.request.get(f"{BASE}/api/auth/config")
    assert config.status == 200, config.text()
    facts["health"] = health.json()
    facts["config"] = config.json()

    if config.json().get("demo_enabled"):
        page.goto(f"{BASE}/login")
        page.get_by_role("button", name="Anh Tri (demo)").wait_for(timeout=30_000)
        page.get_by_role("button", name="Anh Tri (demo)").click()
        page.wait_for_url("**/discover**", timeout=30_000)
        facts["login_redirect"] = page.url.replace(BASE, "")
        page.screenshot(path=str(OUT / "01-discover.png"), full_page=True)

        session = next((c for c in ctx.cookies() if c["name"] == "mentora_session"), {})
        facts["session_cookie"] = {
            "present": bool(session),
            "httpOnly": session.get("httpOnly"),
            "secure": session.get("secure"),
            "sameSite": session.get("sameSite"),
        }
        assert session.get("httpOnly") and session.get("secure"), "session cookie flags"
        assert session.get("sameSite") == "Strict", "session cookie SameSite"
        me = ctx.request.get(f"{BASE}/api/me")
        facts["me"] = {
            "status": me.status,
            "role": me.json().get("role") if me.ok else None,
        }

        for name, path in (
            ("mentors", "/api/mentors?limit=5"),
            ("slots", "/api/slots"),
            ("bookings", "/api/bookings"),
        ):
            response = ctx.request.get(f"{BASE}{path}")
            facts[name] = {"status": response.status}

        admin = ctx.request.get(f"{BASE}/api/admin/credentials")
        facts["non_admin_queue"] = admin.status
        assert admin.status == 403, "non-admin queue must be denied"

        # A write from a foreign Origin must be refused before any mutation.
        other = p.request.new_context(base_url=BASE)
        foreign = other.post(
            "/api/demo/login",
            data={"user_id": "mentor-hao"},
            headers={"Origin": "https://evil.example"},
        )
        facts["foreign_origin_login"] = foreign.status
        assert foreign.status == 403, "foreign-origin write must be denied"

        page.goto(f"{BASE}/credentials")
        expect(page.get_by_test_id("credentials-unavailable")).to_be_visible(
            timeout=30_000
        )
        page.goto(f"{BASE}/admin")
        expect(page.get_by_test_id("admin-unavailable")).to_be_visible(timeout=30_000)
        facts["safe_panels"] = True
        page.screenshot(path=str(OUT / "02-admin-safe.png"), full_page=True)
    else:
        facts["login"] = (
            "skipped: demo auth is disabled; use a real test account manually"
        )
        anonymous = ctx.request.get(f"{BASE}/api/admin/credentials")
        facts["anonymous_queue"] = anonymous.status

    facts["page_errors"] = page_errors
    assert not page_errors, page_errors
    browser.close()

print(json.dumps(facts, indent=2))
print("screenshots:", ", ".join(sorted(f.name for f in OUT.glob("*.png"))))
