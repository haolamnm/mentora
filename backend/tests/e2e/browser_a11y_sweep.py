"""S4-43 (SCRUM-95): responsive, keyboard and recovery sweep over every app screen.

For each role (learner, mentor, admin, signed out) and each screen it can open, at a
390 px phone and a 1280 px laptop, the sweep checks:
- the page renders without a script error and has exactly one h1;
- nothing overflows horizontally;
- every visible form field and every visible button/link has an accessible name;
- Tab reaches a visible control and that control shows a focus indicator.
Then, per role, the main screen is loaded with the API failing and must show a message
instead of a blank or broken page, and recover when the API is back.

Needs API :8039 (MENTORA_DEMO_AUTH=1) and the production web server :3039 on a
disposable database:

    uv run --project backend python backend/tests/e2e/browser_a11y_sweep.py
"""

import os
import sys

from playwright.sync_api import Page, sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeout

BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")
DB = os.getenv("MENTORA_E2E_DATABASE_URL", "")
assert not DB.rstrip("/").endswith("/mentora_s4"), "Use a disposable database."

SCREENS = {
    None: ["/", "/login"],
    "learner-tri": [
        "/feed",
        "/discover",
        "/connections",
        "/learn",
        "/booking",
        "/booking?mentor=mentor-hao",
        "/mentors/mentor-hao",
        "/progress",
        "/reviews",
        "/resources",
    ],
    "mentor-hao": [
        "/feed",
        "/connections",
        "/learn",
        "/booking",
        "/progress",
        "/credentials",
        "/resources",
    ],
    "admin-demo": [
        "/admin",
        "/admin/resources?tab=reports",
        "/admin/resources?tab=catalogue",
        "/discover",
        "/resources",
    ],
}
# The screen each role lands on, loaded once with the API failing.
RECOVERY = {"learner-tri": "/learn", "mentor-hao": "/learn", "admin-demo": "/admin"}
VIEWPORTS = [(390, 844), (1280, 900)]

# Returns a list of problems found on the current page.
AUDIT = """
() => {
  const problems = [];
  const visible = el => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none';
  };
  const h1 = [...document.querySelectorAll('h1')].filter(visible);
  if (h1.length !== 1) problems.push(`${h1.length} visible h1`);
  const width = document.documentElement.scrollWidth;
  if (width > window.innerWidth + 1) problems.push(`overflows: ${width}px > ${window.innerWidth}px`);
  const nameOf = el => (el.getAttribute('aria-label') || '').trim()
    || (el.getAttribute('aria-labelledby') || '').split(/\\s+/).map(id => document.getElementById(id)?.textContent || '').join('').trim()
    || (el.labels ? [...el.labels].map(l => l.textContent).join('').trim() : '')
    || (el.getAttribute('title') || '').trim();
  for (const el of document.querySelectorAll('input, select, textarea')) {
    if (el.type === 'hidden' || !visible(el)) continue;
    if (el.type === 'file' && el.labels && el.labels.length) continue;
    if (!nameOf(el)) problems.push(`unnamed field <${el.tagName.toLowerCase()} name=${el.name || '?'} placeholder=${el.placeholder || '?'}>`);
  }
  for (const el of document.querySelectorAll('button, a[href], [role=button], [role=tab]')) {
    if (!visible(el)) continue;
    const text = (el.innerText || '').trim() || nameOf(el)
      || [...el.querySelectorAll('img[alt], svg[aria-label]')].map(i => i.getAttribute('alt') || i.getAttribute('aria-label')).join('').trim();
    if (!text) problems.push(`unnamed control <${el.tagName.toLowerCase()} class=${(el.className + '').slice(0, 40)}>`);
  }
  return problems;
}
"""

FOCUS = """
() => {
  const el = document.activeElement;
  if (!el || el === document.body) return 'nothing focused';
  const r = el.getBoundingClientRect();
  if (r.width === 0 || r.height === 0) return `focused element is invisible <${el.tagName.toLowerCase()}>`;
  const s = getComputedStyle(el);
  const ring = (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || s.boxShadow !== 'none';
  return ring ? '' : `no focus indicator on <${el.tagName.toLowerCase()}> "${(el.innerText || '').trim().slice(0, 30)}"`;
}
"""


def signed_in(browser, user_id, width, height):
    context = browser.new_context(viewport={"width": width, "height": height})
    if user_id:
        login = context.request.post(
            BASE + "/api/demo/login", data={"user_id": user_id}
        )
        assert login.status == 200, (user_id, login.status)
    return context


def settle(page: Page):
    # Some screens poll (booking, study room), so the network never goes idle.
    page.wait_for_load_state("load")
    try:  # wait for the screen's heading instead of a fixed delay
        page.locator("h1").first.wait_for(state="attached", timeout=8000)
    except PlaywrightTimeout:
        pass  # the audit reports the missing h1
    page.wait_for_timeout(500)


def main():
    failures: list[str] = []
    checked = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for user_id, paths in SCREENS.items():
            who = user_id or "signed-out"
            for width, height in VIEWPORTS:
                context = signed_in(browser, user_id, width, height)
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda err, errors=errors: errors.append(str(err)))
                for path in paths:
                    errors.clear()
                    page.goto(BASE + path)
                    settle(page)
                    where = f"{who} {width}px {path}"
                    problems = page.evaluate(AUDIT)
                    page.locator("body").click(position={"x": 2, "y": 2})
                    page.keyboard.press("Tab")
                    focus = page.evaluate(FOCUS)
                    if focus:
                        problems.append(focus)
                    problems += [f"script error: {e[:120]}" for e in errors]
                    checked += 1
                    if problems:
                        failures.append(f"{where}: " + "; ".join(problems))
                        print(f"FAIL {where}: " + "; ".join(problems))
                    else:
                        print(f"ok   {where}")
                context.close()

        # Recovery: the landing screen with the API down, then back up.
        for user_id, path in RECOVERY.items():
            context = signed_in(browser, user_id, 1280, 900)
            page = context.new_page()
            page.goto(
                BASE + "/feed" if user_id != "admin-demo" else BASE + "/resources"
            )
            settle(page)
            page.route(
                "**/api/**",
                lambda route: (
                    route.fulfill(
                        status=503,
                        json={
                            "detail": {
                                "code": "unavailable",
                                "message": "Service unavailable",
                            }
                        },
                    )
                    if "/api/auth" not in route.request.url
                    and "/api/me" not in route.request.url
                    else route.continue_()
                ),
            )
            page.goto(BASE + path)
            settle(page)
            where = f"{user_id} recovery {path}"
            shown = page.evaluate(
                "() => [...document.querySelectorAll('[role=alert], [role=status]')]"
                ".filter(e => e.innerText.trim()).length"
            )
            if shown == 0:
                failures.append(f"{where}: no message while the API is down")
                print(f"FAIL {where}: no message while the API is down")
            page.unroute("**/api/**")
            page.reload()
            settle(page)
            if page.locator("h1").count() != 1:
                failures.append(f"{where}: did not recover after the API came back")
                print(f"FAIL {where}: did not recover")
            else:
                print(f"ok   {where}")
            checked += 1
            context.close()
        browser.close()

    print(f"\n{checked} checks, {len(failures)} failing")
    if failures:
        sys.exit(1)
    print("PASS browser_a11y_sweep")


if __name__ == "__main__":
    main()
