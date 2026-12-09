# Feature Specification: Study feed and mentor profile page (Deferred)
Performed: Le Nguyen Anh Tri (AI-assisted) | Reviewed: Nguyen Minh Duc | Edited: Lam Chi Hao (AI-assisted)

**Feature Branch**: `feature/sprint4-tri-social-feed`

**Created**: 2026-11-15 · **Revised**: 2026-11-28

**Status**: **Implemented.** The screens and the backend are wired end to end: `features/feed/` serves `/api/feed`, `/api/posts`, the Helpful toggle and replies over the `posts`, `replies` and `post_helpfuls` tables from `backend/migrations/013_feed.sql`. US4, the mentor profile page, is specified in `004-mentor-profile`.

**Input**: Tri Le, 2026-11-15: "nhìn như mạng xã hội, giống LinkedIn" (look like a social network, like LinkedIn), including the feed. The screens were built against [contracts/feed-api.md](contracts/feed-api.md), which no one has implemented yet.

## Why

Tri's original design (`docs/management/project_proposal.md` §3.2 "LinkedIn-style showcase", `docs/analysis-and-design/ui_design.md` Screen 0 feed and Screen 1 mentor profile) treats Mentora as an academic social network: mentors and learners are people with visible profiles and activity, not only rows in a search. On 2026-11-15 Tri asked for that look and feel: "nhìn như mạng xã hội, giống LinkedIn", including the feed.

## User Scenarios & Testing *(mandatory)*

The stories below describe the merged behaviour. US1–US3 run against the feed API; `backend/tests/test_feed.py` covers the limits, author-only delete and row-level security.

**US1 — Read the study feed.** A signed-in user opens `/feed` and sees recent posts from the community, newest first: questions from learners, mentors offering open times, and study tips. Each post shows the author's photo or initials, name, role, headline, time, kind, text and tags.
- A mentor's offer post shows the mentor's next open time, read live from stored slots, with a "Book" action for learners. It never shows a time that is no longer free.
- Empty, loading, error/retry and "load more" states exist.

**US2 — Post.** Any signed-in user writes a post (1–2,000 characters, up to 5 tags). Learners can post a *question*; mentors can post a *question*, *offer* or *tip*. The author can delete their own post. Text is rendered as text, never HTML.

**US3 — React and reply.** A user can mark a post "Helpful" (once, toggle) and write a reply (1–1,000 characters). Counts come from stored rows. Authors can delete their own replies.

**US4 — Mentor profile page (implemented).** `/mentors/<id>` shows a published mentor's stored profile, credential status, track record from completed sessions, reviews from FG7 and a Connect or Book action. Unpublished or unknown profiles show "not available". The recent-posts block waits for the feed. Specified in `004-mentor-profile`.

**US5 — Social shell.** `/feed` uses three columns on desktop: the viewer's own card (left), the feed (centre), suggested mentors for the viewer (right, from `GET /api/mentors`). On mobile, columns stack and the feed comes first. The deck in `/discover` links to each mentor's profile page.

## Safety and privacy
- Only signed-in users can read or write. Posts are visible to all signed-in users, so the composer warns: "Everyone on Mentora can see this. Don't share phone numbers or personal details."
- No homework solving by Meowtor is introduced here (constitution).
- Moderation: authors delete their own content; reporting and administrator removal are left to the admin screens (S4-34) through a `removed_at` column that already hides content.
- Server-side limits: text lengths, tag count/length, kind allowed by role, one Helpful per user per post, author-only delete (enforced by RLS and service checks).

## Out of scope
Following/connections, notifications, direct messages, images/attachments, ranking by engagement, Meowtor-generated posts.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: When the feed API is unavailable, the feed MUST show an "unavailable" state and never sample posts (the fallback exists in `frontend/src/app/feed/page.tsx`).
- **FR-002**: The feed MUST let only signed-in users read and write, and MUST enforce text, tag and role limits on the server.
- **FR-003**: Posts and replies MUST be rendered as text, never HTML.

### Key Entities

- **Post**, **Reply**, **Helpful mark**: `posts`, `replies` and `post_helpfuls` in `backend/migrations/013_feed.sql`; author cards, Helpful totals and the next open slot come from `SECURITY DEFINER` functions.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: `/feed` shows 0 invented posts when the API is unavailable (checked in PR #122).
- **SC-002**: A learner post over 2,000 characters, with more than 5 tags or an offer kind, is rejected by the server before it is stored.
- **SC-003**: A non-author receives 404 when deleting a post or reply, and one user's Helpful marks are never returned to another user.

## Assumptions

- The feed is not one of the two functional groups graded in PA4. It was built after the graded groups, so its delivery does not change the PA4 scope.
