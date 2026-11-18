# Feature specification: study feed and mentor profiles
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending. Edited: Tri Le.

Created 2026-11-15. Tri lane, Sprint 4. **Not in the Sprint 4 plan yet:** this file is also the ticket proposal for Hao Lam (planner). No Jira key exists; do not mark any Jira item Done from this work until Hao adds the ticket and a human peer approves the PR.

**Scope of Tri's lane: UI/UX only.** The screens are built against the contract in [contracts/feed-api.md](contracts/feed-api.md). Until a teammate implements it, the screens run on clearly labelled sample data (`frontend/src/lib/feed-samples.ts`) and say that nothing is saved. Where real endpoints already exist on `main` (`/api/me`, `GET /api/mentors`, booking), the screens use them.

## Why
Tri's original design (`docs/management/project_proposal.md` §3.2 "LinkedIn-style showcase", `docs/analysis-and-design/ui_design.md` Screen 0 feed and Screen 1 mentor profile) treats Mentora as an academic social network: mentors and learners are people with visible profiles and activity, not only rows in a search. On 2026-11-15 Tri asked for that look and feel: "nhìn như mạng xã hội, giống LinkedIn", including the feed.

## User stories
**US1 — Read the study feed.** A signed-in user opens `/feed` and sees recent posts from the community, newest first: questions from learners, mentors offering open times, and study tips. Each post shows the author's photo or initials, name, role, headline, time, kind, text and tags.
- A mentor's offer post shows the mentor's next open time, read live from stored slots, with a "Book" action for learners. It never shows a time that is no longer free.
- Empty, loading, error/retry and "load more" states exist.

**US2 — Post.** Any signed-in user writes a post (1–2,000 characters, up to 5 tags). Learners can post a *question*; mentors can post a *question*, *offer* or *tip*. The author can delete their own post. Text is rendered as text, never HTML.

**US3 — React and reply.** A user can mark a post "Helpful" (once, toggle) and write a reply (1–1,000 characters). Counts come from stored rows. Authors can delete their own replies.

**US4 — Mentor profile page.** `/mentors/<id>` shows a published mentor as a profile page: cover band, photo or initials, name, headline, grade-check status, languages, level, subjects; About; Experience (labelled as the mentor's words); courses; track record from completed sessions; reviews ("No reviews yet" until S4-35); their recent posts; and a Book action with open times. Unpublished or unknown profiles return a clear "not available" page.

**US5 — Social shell.** `/feed` uses three columns on desktop: the viewer's own card (left), the feed (centre), suggested mentors for the viewer (right, from `GET /api/mentors`). On mobile, columns stack and the feed comes first. The deck in `/discover` links to each mentor's profile page.

## Safety and privacy
- Only signed-in users can read or write. Posts are visible to all signed-in users, so the composer warns: "Everyone on Mentora can see this. Don't share phone numbers or personal details."
- No homework solving by Meowtor is introduced here (constitution).
- Moderation: authors delete their own content; reporting and administrator removal are left to the admin screens (S4-34) through a `removed_at` column that already hides content.
- Server-side limits: text lengths, tag count/length, kind allowed by role, one Helpful per user per post, author-only delete (enforced by RLS and service checks).

## Out of scope
Following/connections, notifications, direct messages, images/attachments, ranking by engagement, Meowtor-generated posts.
