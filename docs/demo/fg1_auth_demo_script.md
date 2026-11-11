# FG1 Demo Video Script — Authentication & Role Setup
## Mentora - PA3 Section E Video Demonstration (SCRUM-41)

**Course:** CSC13002 - Introduction to Software Engineering (24C04)  
**Author:** Tri Le  
**Review:** Hao Lam  
**Edit:** Tri Le  
**Version:** 1.0  
**Date:** 2026-11-11

---

## 1. Video Brief
*Author: Tri Le | Review: Hao Lam | Edit: Tri Le*

| Item | Specification |
| :--- | :--- |
| **Functional group** | FG1 — Authentication & Role-Based Access Control (Vision Doc 5.1, UC-01) |
| **Length** | 3:00 – 3:30 target; hard limits 2:00 – 4:00 |
| **Format** | 1920x1080, 30 fps, MP4 (H.264 + AAC 48 kHz) |
| **Narration** | English, one narrator, recorded with an external or headset microphone in a quiet room |
| **Publishing** | YouTube, **Unlisted**, titled *"Mentora (Group 09) — FG1 Authentication & Role Setup Demo (PA3)"* |
| **Link placement** | `README.md` → *Demo Video* section, and the PA3 submission documents |

**Definition of Done (from SCRUM-41)**

- [ ] The video is 1080p with clear narration and no clipped or noisy audio.
- [ ] It shows all five segments in order: introduction, Google SSO, role onboarding, RBAC protection, and the Spec Kit code and test walkthrough.
- [ ] Every feature is shown running live. No mock-ups are cut in.
- [ ] The YouTube link is live (Unlisted) and added to `README.md`.

---

## 2. Pre-Recording Checklist
*Author: Tri Le | Review: Hao Lam | Edit: Tri Le*

1. Start the backend and the frontend by following `src/README.md`. Point the backend at the demo database.
2. Prepare **three Google accounts** (or dev-login identities if Google OAuth is not configured yet). Say this on camera.
   - **A — new user:** has never signed in, so onboarding appears.
   - **B — returning mentee:** already onboarded as a Mentee.
   - **C — suspended user:** an account with `account_status = suspended` in the seed data.
3. Open a **fresh Chrome profile** or an incognito window so that no cookies are left from earlier runs. This is the ticket's "clean browser instance" requirement.
4. Set the browser zoom to 110%, hide the bookmarks bar, and close unrelated tabs. Turn on Do Not Disturb.
5. Open VS Code with these tabs ready: `src/specs/001-auth-role-setup/spec.md`, `tasks.md`, the backend auth router, the `require_role` dependency, and the backend test file.
6. Open a terminal in `src/backend`, ready to run `uv run pytest -q`.
7. Open DevTools → **Application → Cookies** in a docked panel, ready to show the cookie flags.
8. Recorder: OBS Studio at 1920x1080 canvas and output, 30 fps, CRF 18–20 or 12 Mbps. Record a 10-second audio test and listen back to it first.

---

## 3. Shot List & Narration
*Author: Tri Le | Review: Hao Lam | Edit: Tri Le*

Timings are cumulative targets. Narration in *italics* is read aloud. Text in brackets is the on-screen action.

### Segment 1 — System Introduction (0:00 – 0:25)

| Time | On Screen | Narration |
| :--- | :--- | :--- |
| 0:00 | Mentora landing page with the Meowtor mascot. A title card overlay reads *"Group 09 — FG1 Authentication & Role Setup"*. | *"Hi, we're Group 09. This is Mentora, a peer-mentoring platform that connects high-school and university students with verified peer mentors."* |
| 0:12 | Slow scroll over the landing page. | *"Everything starts with secure sign-in and the right role. In this demo we show the first functional group, Authentication and Role Setup, running end to end: a Next.js frontend, a FastAPI backend, and a PostgreSQL database."* |

### Segment 2 — Google SSO Authentication (0:25 – 1:05)

| Time | On Screen | Narration |
| :--- | :--- | :--- |
| 0:25 | [Fresh incognito window → open `/mentee` directly.] The app redirects to `/login?next=/mentee`. | *"First, a protected page. We're not signed in, so the route guard sends us to the login page and remembers where we were going."* |
| 0:35 | [Click **Sign in with Google** → Google account chooser → choose account **A**.] | *"Mentora accepts any Google account. There is no school-domain restriction."* |
| 0:45 | [After the redirect, open the DevTools cookie panel and highlight the auth cookie.] | *"The backend checked Google's ID token, created the user, and issued a JWT. The JWT is stored in an HttpOnly, SameSite=Lax cookie, so page scripts can't read it and cross-site requests can't use it."* |
| 0:58 | [Optional: return to `/login`, cancel the Google popup, and show the red *"Sign-in failed, please try again"* banner.] | *"If Google sign-in fails or is cancelled, the user sees a friendly error instead of a broken page."* |

### Segment 3 — Role Onboarding Selection (1:05 – 1:40)

| Time | On Screen | Narration |
| :--- | :--- | :--- |
| 1:05 | `/onboarding` with two role cards, **Mentee** and **Mentor**, plus a school-level selector. | *"Because this is account A's first sign-in, the account is still pending, so Mentora asks for a role before anything else."* |
| 1:15 | [Choose **Mentee** and **University** → **Continue**.] The app lands on the Mentee dashboard. | *"We choose Mentee at university level. Admin can never be self-selected here; only an existing administrator can grant it."* |
| 1:27 | [Sign out → sign in as returning account **B**.] The app goes straight to the Mentee dashboard. | *"A returning user skips onboarding and goes straight to their own dashboard, or to the page they originally asked for."* |

### Segment 4 — Role-Based Dashboard Protection (1:40 – 2:25)

| Time | On Screen | Narration |
| :--- | :--- | :--- |
| 1:40 | [As mentee **B**, type `/admin` into the address bar.] The app redirects to `/forbidden`. | *"Now the key test. As a mentee, I try to open the admin console. The guard checks my role and blocks me."* |
| 1:52 | [Type `/mentor`.] The app redirects to `/forbidden`. | *"The mentor dashboard is blocked too."* |
| 2:00 | [Terminal: `curl -i -b cookies.txt http://localhost:8000/api/admin/overview`, which returns **403**.] | *"The block isn't just in the frontend. Calling the admin API directly with the same cookie returns 403 Forbidden, because the FastAPI dependency enforces the role on every request."* |
| 2:12 | [Sign out → sign in as suspended account **C**.] The `/suspended` page shows the dispute contact link. | *"Finally, a suspended account. Instead of an error, the user sees a clear explanation and a link to contact us and dispute the decision."* |

### Segment 5 — Spec Kit Code & Test Walkthrough (2:25 – 3:20)

| Time | On Screen | Narration |
| :--- | :--- | :--- |
| 2:25 | VS Code showing `spec.md`, with the user story *"First-time sign-in and role onboarding"* and its acceptance scenarios highlighted. | *"We built this feature with GitHub Spec Kit. It started from this specification, which comes straight from use case UC-01 and our project constitution."* |
| 2:37 | Split view: `tasks.md` on the left with one task ID highlighted (e.g. *"Implement `require_role` dependency"*), and on the right the matching code in the backend. | *"Spec Kit turned the spec into a plan and numbered tasks. Here is one task, and here is the code that implements it, so every line of code traces back to a requirement."* |
| 2:52 | Scroll the test file and point at the test names: first-time login, suspended 403, mentee blocked from admin, and cookie flags. | *"Each acceptance scenario has an automated test: first-time onboarding, returning users, suspended accounts, role blocking, and the cookie security flags."* |
| 3:05 | Terminal: `uv run pytest -q` → all tests pass. | *"And they all pass."* |
| 3:12 | End card: Mentora logo, the YouTube URL, and *"Next: FG2 Mentor Discovery"*. | *"That's FG1, Authentication and Role Setup. Thanks for watching."* |

---

## 4. Design Questions from SCRUM-41
*Author: Tri Le | Review: Hao Lam | Edit: Tri Le*

**Q1. How can the video show the alignment between the Spec Kit specification and the code in under 45 seconds?**
Segment 5 uses one **traceability chain** instead of a tour of files: spec acceptance scenario → task ID in `tasks.md` → the function that implements it → the test that checks it → a passing test run. Use the same requirement for the whole chain. The best choice is *"a mentee cannot access admin routes"*, because the audience has just watched it happen in Segment 4. The chain takes about 40 s. Keep each file on screen for at least 3 s and highlight the matching line, so the viewer can follow the link without pausing.

**Q2. Which scenario best proves that role-based access control really works?**
A mentee first tries to open `/admin` in the browser and is redirected to `/forbidden`. The same cookie is then replayed with `curl` against `/api/admin/overview` and gets `403`. The browser redirect alone could be a cosmetic guard on the frontend. The direct API call shows that the **backend** enforces the role, which is the property that matters for security. The suspended-account page completes the picture by showing access denied because of account status rather than role.

---

## 5. Recording, Editing & Publishing Steps
*Author: Tri Le | Review: Hao Lam | Edit: Tri Le*

1. Record each segment as a **separate take**, then trim and join them in DaVinci Resolve, CapCut, or iMovie. Remove dead air longer than 1.5 s.
2. Normalize the audio to about −16 LUFS and add a light noise gate. Do not add background music under the narration.
3. Add burned-in captions, or upload an `.srt` file to YouTube. This helps with accessibility and with grading.
4. Export as 1080p30 H.264 MP4 and check that the length is between 2:00 and 4:00.
5. Upload to YouTube: set visibility to **Unlisted**, set *Made for kids* to **No**, and add chapters in the description using the segment timestamps:
   ```
   0:00 Introduction
   0:25 Google SSO authentication
   1:05 Role onboarding
   1:40 Role-based access control
   2:25 Spec Kit code & tests
   ```
6. Open the link in a signed-out browser to confirm that anyone with the link can watch it.
7. Replace the placeholder link in `README.md` → *Demo Video*, and in the PA3 submission document.
