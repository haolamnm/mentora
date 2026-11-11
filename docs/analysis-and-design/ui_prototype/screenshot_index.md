# Mentora UI Prototype: Screenshot Index (PA3-UI-01)

High-fidelity screens for the basic and alternative flows of UC-01 to UC-11, rendered from the Next.js prototype in `ui-prototype/`. Every alternative state can be opened in the browser with a `?state=` query parameter (for example `/booking?state=conflict`). A prototype-only state switcher in the bottom-left corner lists the states for each screen; it is hidden in these screenshots.

All names, grades and documents are mock data.

**How to regenerate**

```bash
cd ui-prototype
npm run build && npx next start -p 3137 &
npx playwright install chromium   # first time only
node scripts/capture-screens.mjs  # writes to docs/analysis-and-design/screenshots/uc-XX/
```

Desktop shots are 1440×900. UC-01, UC-02 and UC-05 also have 390×844 mobile shots. File names follow `NN-main-…` for the main success scenario and `NN-alt-<step>-…` for extensions, using the step numbers in `docs/requirements/use_cases.md`.

---

## UC-01 Sign In with Google Account (`/login`, `/onboarding`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-signin.png](../screenshots/uc-01/01-main-signin.png) | Main 1–2: landing card with a single "Sign in with Google" button; copy says any Google account works and there is no domain restriction |
| 2 | [02-alt-3a-first-login-onboarding.png](../screenshots/uc-01/02-alt-3a-first-login-onboarding.png) | Alt 3a: first-time login, where the user picks a role (Student/Mentor) and school level (THPT/ĐH) |
| 3 | [03-alt-3b-oauth-failed.png](../screenshots/uc-01/03-alt-3b-oauth-failed.png) | Alt 3b: OAuth failed or denied, showing the "Sign-in failed, please try again" banner |
| 4 | [04-alt-4a-suspended.png](../screenshots/uc-01/04-alt-4a-suspended.png) | Alt 4a: suspended account, showing "Account under review" and denying access |
| 5 | [05-main-signin-mobile.png](../screenshots/uc-01/05-main-signin-mobile.png) | Main 1–2 on mobile (390 px) |
| 6 | [06-alt-3b-oauth-failed-mobile.png](../screenshots/uc-01/06-alt-3b-oauth-failed-mobile.png) | Alt 3b on mobile |

## UC-02 Discover & Match a Peer Mentor (`/discover`, `/profile`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-discover-results.png](../screenshots/uc-02/01-main-discover-results.png) | Main 1–3: course search with facets, and match cards with Meowtor's compatibility breakdown |
| 2 | [02-main-mentor-profile.png](../screenshots/uc-02/02-main-mentor-profile.png) | Main 4: verified mentor profile with credentials, reviews and the Book CTA |
| 3 | [03-alt-3a-no-results.png](../screenshots/uc-02/03-alt-3a-no-results.png) | Alt 3a: no mentor for the filter, so the screen suggests adjacent subjects and unfiltered mentors |
| 4 | [04-alt-4a-unverified-mentor.png](../screenshots/uc-02/04-alt-4a-unverified-mentor.png) | Alt 4a: mentor pending verification, with a warning banner and no verified badge |
| 5 | [05-main-discover-results-mobile.png](../screenshots/uc-02/05-main-discover-results-mobile.png) | Main 1–3 on mobile, with the bottom tab bar |
| 6 | [06-alt-3a-no-results-mobile.png](../screenshots/uc-02/06-alt-3a-no-results-mobile.png) | Alt 3a on mobile |

## UC-03 Book a Conflict-Free Session (`/booking`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-pick-slot.png](../screenshots/uc-03/01-main-pick-slot.png) | Main 1–3: pick an open slot in the mentor's week, with a Meowtor topic suggestion |
| 2 | [02-alt-3b-brief-intake.png](../screenshots/uc-03/02-alt-3b-brief-intake.png) | Alt 3b: the student writes a study brief for Meowtor to turn into a session plan |
| 3 | [03-alt-ai-rate-limited.png](../screenshots/uc-03/03-alt-ai-rate-limited.png) | Alt (LLM 429): "Meowtor is catching its breath", so a standard plan is used and booking still continues |
| 4 | [04-alt-409-slot-conflict.png](../screenshots/uc-03/04-alt-409-slot-conflict.png) | Alt (409): the slot was just taken; nothing is charged and the next free slots are offered |
| 5 | [05-main-confirmed.png](../screenshots/uc-03/05-main-confirmed.png) | Main 5: booking confirmed with a Google Meet link and a calendar entry |

## UC-04 Conduct Private Study Session with Meowtor (`/study-room`, `/session/archived`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-live-workspace.png](../screenshots/uc-04/01-main-live-workspace.png) | Main: LIVE two-person WYSIWYG notes with presence avatars, named carets, LaTeX/code blocks and Meowtor guiding questions |
| 2 | [02-main-shared-whiteboard.png](../screenshots/uc-04/02-main-shared-whiteboard.png) | Main: shared whiteboard tab in the same live room |
| 3 | [03-alt-meowtor-refuses-solution.png](../screenshots/uc-04/03-alt-meowtor-refuses-solution.png) | Alt: a student asks for a graded solution; Meowtor refuses and offers a guiding question instead |
| 4 | [04-alt-off-topic-redirect.png](../screenshots/uc-04/04-alt-off-topic-redirect.png) | Alt: an off-topic request is redirected back to the session topic |
| 5 | [05-alt-meet-link-failed.png](../screenshots/uc-04/05-alt-meet-link-failed.png) | Alt: Google Meet link failed, with a "Regenerate link" banner; the notes keep working |
| 6 | [06-alt-disconnected-offline-edits.png](../screenshots/uc-04/06-alt-disconnected-offline-edits.png) | Alt: connection lost; "Reconnecting…" banner, edits saved locally and 3 edits queued |
| 7 | [07-alt-reconnected-merged.png](../screenshots/uc-04/07-alt-reconnected-merged.png) | Alt: back online, with a toast saying 3 offline edits were merged |
| 8 | [08-main-archived-read-only.png](../screenshots/uc-04/08-main-archived-read-only.png) | Post-condition: session ended; ARCHIVED read-only snapshot with editing disabled and an "Open synthesis" CTA |

## UC-05 Complete Session & Generate Study Synthesis (`/post-session`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-end-session-wrapup.png](../screenshots/uc-05/01-main-end-session-wrapup.png) | Main 1: the mentor ends the session and submits rough notes; only text (no audio or video) is sent to Meowtor |
| 2 | [02-main-synthesis-ready.png](../screenshots/uc-05/02-main-synthesis-ready.png) | Main 2–3: synthesis ready, with concept summary, 3-day plan, MCQ quiz and Hard/Good/Easy flashcards |
| 3 | [03-main-mentor-marks-done.png](../screenshots/uc-05/03-main-mentor-marks-done.png) | Main 2–4: session marked completed; flashcards created, the student notified and the notes archived read-only |
| 4 | [04-alt-ai-timeout.png](../screenshots/uc-05/04-alt-ai-timeout.png) | Alt: LLM timeout; notes are safe and a "Regenerate synthesis" button is shown |
| 5 | [05-alt-rate-limited-heuristic.png](../screenshots/uc-05/05-alt-rate-limited-heuristic.png) | Alt: rate-limited, so a heuristic synthesis carries a "Standard plan · heuristic" badge |
| 6 | [06-alt-blank-notes.png](../screenshots/uc-05/06-alt-blank-notes.png) | Alt: blank notes, so synthesis is skipped and the student is told why |
| 7 | [07-main-synthesis-ready-mobile.png](../screenshots/uc-05/07-main-synthesis-ready-mobile.png) | Main 2–3 on mobile |
| 8 | [08-alt-ai-timeout-mobile.png](../screenshots/uc-05/08-alt-ai-timeout-mobile.png) | Alt (timeout) on mobile |

## UC-06 Publish Mentor Profile & Availability (`/mentor/profile/edit`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-edit-profile.png](../screenshots/uc-06/01-main-edit-profile.png) | Main 1–3: background, credential uploads, mentee scope and weekly availability grid |
| 2 | [02-alt-1a-missing-credential.png](../screenshots/uc-06/02-alt-1a-missing-credential.png) | Alt 1a: missing required credential and course; submission blocked and the fields highlighted |
| 3 | [03-main-submitted-pending.png](../screenshots/uc-06/03-main-submitted-pending.png) | Main 4: published with "Pending verification" status and queued for UC-10 |

## UC-07 Upload Course Resource (`/mentor/resources/upload`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-uploading.png](../screenshots/uc-07/01-main-uploading.png) | Main 1–2: direct-to-storage PDF upload in progress, with course/week tagging |
| 2 | [02-main-published.png](../screenshots/uc-07/02-main-published.png) | Main 3: live in the CS162 library with the download counter at 0 |
| 3 | [03-alt-1a-url-expired.png](../screenshots/uc-07/03-alt-1a-url-expired.png) | Alt 1a: presigned URL expired, so a new link is issued and the upload resumes |
| 4 | [04-alt-2a-upload-failed.png](../screenshots/uc-07/04-alt-2a-upload-failed.png) | Alt 2a: upload failed at 73%; nothing is published and a Retry button is shown |

## UC-08 Rate & Review Mentor (`/review`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-rate-session.png](../screenshots/uc-08/01-main-rate-session.png) | Main 1: rate clarity, patience and punctuality, and add a comment |
| 2 | [02-main-submitted.png](../screenshots/uc-08/02-main-submitted.png) | Main 2–3: review stored, mentor average recalculated, badge awarded |
| 3 | [03-alt-1a-not-completed.png](../screenshots/uc-08/03-alt-1a-not-completed.png) | Alt 1a: booking not completed yet, so the review form is disabled |
| 4 | [04-alt-2a-duplicate.png](../screenshots/uc-08/04-alt-2a-duplicate.png) | Alt 2a: a review already exists, so the existing review is shown read-only |
| 5 | [05-alt-profanity-blocked.png](../screenshots/uc-08/05-alt-profanity-blocked.png) | Alt: comment breaks community guidelines; inline "Please rephrase" error and Submit disabled |

## UC-09 View Learning & Teaching Analytics (`/dashboard`, `/mentor/analytics`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-student-progress.png](../screenshots/uc-09/01-main-student-progress.png) | Main (student): study hours, flashcard recall, mastered topics, upcoming sessions and confidence trend |
| 2 | [02-main-mentor-analytics.png](../screenshots/uc-09/02-main-mentor-analytics.png) | Main (mentor): teaching hours, rating, mentee retention and feedback trend |
| 3 | [03-alt-1a-no-data.png](../screenshots/uc-09/03-alt-1a-no-data.png) | Alt 1a: no study history yet, so an empty state offers "Find your first mentor" |

## UC-10 Verify Mentor Credentials (`/admin/verification`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-review-documents.png](../screenshots/uc-10/01-main-review-documents.png) | Main 1: queue, document viewer from private storage, and a claims-vs-document checklist |
| 2 | [02-main-approved.png](../screenshots/uc-10/02-main-approved.png) | Main 2: approved, so the verified badge is enabled and the mentor is notified |
| 3 | [03-alt-2a-reject-with-reason.png](../screenshots/uc-10/03-alt-2a-reject-with-reason.png) | Alt 2a: reject modal with a mandatory reason and message; the empty message shows a validation error |

## UC-11 Moderate Content & Manage Catalogue (`/admin/moderation`)

| # | Screenshot | Flow / step |
|---|---|---|
| 1 | [01-main-reports-queue.png](../screenshots/uc-11/01-main-reports-queue.png) | Main 1: reports queue sorted by severity, with context and Warn / Hide / Suspend actions |
| 2 | [02-main-item-hidden.png](../screenshots/uc-11/02-main-item-hidden.png) | Main 2: item hidden, the action logged and the owner notified |
| 3 | [03-alt-1a-no-reports.png](../screenshots/uc-11/03-alt-1a-no-reports.png) | Alt 1a: no reports, so the queue shows an empty state |
| 4 | [04-main-edit-catalogue.png](../screenshots/uc-11/04-main-edit-catalogue.png) | Main 3: edit the course catalogue (code, name, department) and retire an old code |

---

## Design questions

### 1. How does the UI show that Meowtor is a study assistant, not a chatbot that gives answers?

- **Permanent label.** Wherever Meowtor appears (the study-room dock, the floating copilot, the synthesis header) it carries the badge **"Study booster · asks, never answers"**. The dock header also says: "I help you think it through with questions. I never write graded solutions."
- **No free-form chat box.** The student cannot type an open prompt. They choose from constrained actions ("Give me a smaller hint", "Check my reasoning", "Quiz me on this") or fill in a scaffold that starts with **"I'm stuck on…"**. The footer under the input reads "Meowtor answers with guiding questions only."
- **Questions look like questions.** Meowtor's replies are labelled cards ("GUIDING QUESTION · HINT 1 OF 3"), not plain chat bubbles. The hint count shows the help is rationed on purpose.
- **Refusal is a designed state** (UC-04 #3). Asking for a graded solution produces an "I can't write graded solutions" card that turns the request back into a question.
- **The human mentor comes first.** The copy says "Hao Lam is your teacher here." Meowtor only formats notes and asks questions, and the post-session synthesis is labelled "Practice material, not answers to graded work."

### 2. What separates a LIVE two-person workspace from an ARCHIVED read-only note?

| Cue | LIVE (`/study-room`) | ARCHIVED (`/session/archived`) |
|---|---|---|
| Status pill next to the title | Green, pulsing **"Live · 2 editing"** | Grey **"Archived · read-only"** with a lock icon |
| Presence | Coloured HL/AT avatars and remote carets with name labels in the text | Greyed-out avatars and no carets |
| Toolbar | Active formatting tools and "Synced · 42 ms" | Every tool dimmed, plus a lock and **"Editing disabled"** |
| Banner | None (or a connection banner if there is a problem) | Full-width lock banner: "This session has ended. Notes are archived and read-only." with the snapshot timestamp |
| Primary action | Red **End session** and a running timer | Gold **Open synthesis** and a session-record panel (ended at, duration, snapshot version) |
| Meowtor | Active dock that asks guiding questions | Switched off and replaced by a "Study synthesis ready" card |

The two states therefore differ in colour (green vs grey), motion (pulse vs static), iconography (presence vs lock) and the available actions, so the difference does not depend on colour alone (WCAG 2.1 AA, 1.4.1).
