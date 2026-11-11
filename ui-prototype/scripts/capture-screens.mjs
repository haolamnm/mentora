#!/usr/bin/env node
/**
 * Capture high-fidelity prototype screenshots for docs/analysis-and-design/screenshots/.
 *
 * Usage (from ui-prototype/):
 *   npm run build && npx next start -p 3137 &
 *   node scripts/capture-screens.mjs [baseUrl]        # default http://localhost:3137
 *
 * Requires the Playwright Chromium browser: `npx playwright install chromium`.
 * Prototype-only chrome (state switcher, Next dev overlay) is hidden before each shot.
 */
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const BASE = process.argv[2] ?? "http://localhost:3137";
const OUT = resolve(dirname(fileURLToPath(import.meta.url)), "../../docs/analysis-and-design/screenshots");

const DESKTOP = { width: 1440, height: 900 };
const MOBILE = { width: 390, height: 844 };

/** [uc folder, file name (no .png), route, viewport] */
const SHOTS = [
  // UC-01 Sign in with Google
  ["uc-01", "01-main-signin", "/login", DESKTOP],
  ["uc-01", "02-alt-3a-first-login-onboarding", "/onboarding", DESKTOP],
  ["uc-01", "03-alt-3b-oauth-failed", "/login?state=oauth-failed", DESKTOP],
  ["uc-01", "04-alt-4a-suspended", "/login?state=suspended", DESKTOP],
  ["uc-01", "05-main-signin-mobile", "/login", MOBILE],
  ["uc-01", "06-alt-3b-oauth-failed-mobile", "/login?state=oauth-failed", MOBILE],

  // UC-02 Discover & match
  ["uc-02", "01-main-discover-results", "/discover", DESKTOP],
  ["uc-02", "02-main-mentor-profile", "/profile", DESKTOP],
  ["uc-02", "03-alt-3a-no-results", "/discover?state=empty", DESKTOP],
  ["uc-02", "04-alt-4a-unverified-mentor", "/profile?state=unverified", DESKTOP],
  ["uc-02", "05-main-discover-results-mobile", "/discover", MOBILE],
  ["uc-02", "06-alt-3a-no-results-mobile", "/discover?state=empty", MOBILE],

  // UC-03 Book a session
  ["uc-03", "01-main-pick-slot", "/booking", DESKTOP],
  ["uc-03", "02-alt-3b-brief-intake", "/booking?state=brief-intake", DESKTOP],
  ["uc-03", "03-alt-ai-rate-limited", "/booking?state=ai-limited", DESKTOP],
  ["uc-03", "04-alt-409-slot-conflict", "/booking?state=conflict", DESKTOP],
  ["uc-03", "05-main-confirmed", "/booking?state=confirmed", DESKTOP],

  // UC-04 Private study session
  ["uc-04", "01-main-live-workspace", "/study-room", DESKTOP],
  ["uc-04", "02-main-shared-whiteboard", "/study-room?state=whiteboard", DESKTOP],
  ["uc-04", "03-alt-a4-dock-refuses-solve-request", "/study-room?state=refusal", DESKTOP],
  ["uc-04", "04-alt-off-topic-policy-notice", "/study-room?state=off-topic", DESKTOP],
  ["uc-04", "05-alt-a1-disconnected-offline-edits", "/study-room?state=disconnected", DESKTOP],
  ["uc-04", "06-alt-a1-reconnected-synced", "/study-room?state=reconnected", DESKTOP],
  ["uc-04", "07-alt-a6-unauthorized-403", "/study-room?state=unauthorized", DESKTOP],
  ["uc-04", "08-main-archived-read-only", "/session/archived", DESKTOP],

  // UC-05 Complete session & synthesis
  ["uc-05", "01-main-end-session-wrapup", "/post-session?state=wrapup", DESKTOP],
  ["uc-05", "02-main-synthesis-ready", "/post-session", DESKTOP],
  ["uc-05", "03-main-mentor-marks-done", "/post-session?state=mentor-done", DESKTOP],
  ["uc-05", "04-alt-ai-timeout", "/post-session?state=ai-timeout", DESKTOP],
  ["uc-05", "05-alt-rate-limited-heuristic", "/post-session?state=rate-limited", DESKTOP],
  ["uc-05", "06-alt-blank-notes", "/post-session?state=blank-notes", DESKTOP],
  ["uc-05", "07-main-synthesis-ready-mobile", "/post-session", MOBILE],
  ["uc-05", "08-alt-ai-timeout-mobile", "/post-session?state=ai-timeout", MOBILE],

  // UC-06 Mentor profile
  ["uc-06", "01-main-edit-profile", "/mentor/profile/edit", DESKTOP],
  ["uc-06", "02-alt-1a-missing-credential", "/mentor/profile/edit?state=missing", DESKTOP],
  ["uc-06", "03-main-submitted-pending", "/mentor/profile/edit?state=submitted", DESKTOP],

  // UC-07 Upload resource
  ["uc-07", "01-main-uploading", "/mentor/resources/upload", DESKTOP],
  ["uc-07", "02-main-published", "/mentor/resources/upload?state=success", DESKTOP],
  ["uc-07", "03-alt-1a-url-expired", "/mentor/resources/upload?state=expired", DESKTOP],
  ["uc-07", "04-alt-2a-upload-failed", "/mentor/resources/upload?state=failed", DESKTOP],

  // UC-08 Rate & review
  ["uc-08", "01-main-rate-session", "/review", DESKTOP],
  ["uc-08", "02-main-submitted", "/review?state=submitted", DESKTOP],
  ["uc-08", "03-alt-1a-not-completed", "/review?state=disabled", DESKTOP],
  ["uc-08", "04-alt-2a-duplicate", "/review?state=duplicate", DESKTOP],
  ["uc-08", "05-alt-profanity-blocked", "/review?state=profanity", DESKTOP],

  // UC-09 Analytics
  ["uc-09", "01-main-student-progress", "/dashboard", DESKTOP],
  ["uc-09", "02-main-mentor-analytics", "/mentor/analytics", DESKTOP],
  ["uc-09", "03-alt-1a-no-data", "/dashboard?state=empty", DESKTOP],

  // UC-10 Verify credentials
  ["uc-10", "01-main-review-documents", "/admin/verification", DESKTOP],
  ["uc-10", "02-main-approved", "/admin/verification?state=approved", DESKTOP],
  ["uc-10", "03-alt-2a-reject-with-reason", "/admin/verification?state=reject", DESKTOP],

  // UC-11 Moderation & catalogue
  ["uc-11", "01-main-reports-queue", "/admin/moderation", DESKTOP],
  ["uc-11", "02-main-item-hidden", "/admin/moderation?state=actioned", DESKTOP],
  ["uc-11", "03-alt-1a-no-reports", "/admin/moderation?state=empty", DESKTOP],
  ["uc-11", "04-main-edit-catalogue", "/admin/moderation?state=catalogue", DESKTOP],
];

const HIDE = "[data-proto-chrome],nextjs-portal{display:none!important} *{animation:none!important;transition:none!important;caret-color:transparent!important}";

const browser = await chromium.launch();
const contexts = new Map();
const problems = [];

for (const [uc, name, route, viewport] of SHOTS) {
  const key = `${viewport.width}x${viewport.height}`;
  if (!contexts.has(key)) {
    contexts.set(key, await browser.newContext({ viewport, deviceScaleFactor: 1, isMobile: viewport === MOBILE, hasTouch: viewport === MOBILE }));
  }
  const page = await contexts.get(key).newPage();
  page.on("pageerror", (e) => problems.push(`${route}: ${e.message}`));
  const res = await page.goto(BASE + route, { waitUntil: "networkidle" });
  if (!res || !res.ok()) problems.push(`${route}: HTTP ${res?.status()}`);
  await page.addStyleTag({ content: HIDE });
  await page.waitForTimeout(300);
  const file = `${OUT}/${uc}/${name}.png`;
  mkdirSync(dirname(file), { recursive: true });
  await page.screenshot({ path: file });
  await page.close();
  console.log(`✓ ${uc}/${name}.png  ←  ${route}`);
}

await browser.close();
if (problems.length) {
  console.error("\nProblems:\n" + problems.join("\n"));
  process.exitCode = 1;
}
