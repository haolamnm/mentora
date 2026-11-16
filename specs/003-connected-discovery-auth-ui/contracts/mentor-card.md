# Contract request: mentor card data for the discovery deck
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending. Edited: Tri Le.

Tri's lane is UI/UX only. The `/discover` deck is built against what is on `main` today (`GET /api/mentors`, strategy `stored-profile-v1`). The fields below are **not returned yet**, so the UI shows clearly labelled **Sample** values from `frontend/src/lib/mentor-preview.ts`. When the API returns a field, the real value replaces the sample automatically and the "Sample" label disappears. No backend code is written in this lane.

## Requested additions to each `GET /api/mentors` item

| Field | Type | Meaning | Suggested owner |
| --- | --- | --- | --- |
| `headline` | string ≤120 | One line, self-reported ("Third-year CS student at HCMUS") | Minh S4-06 / Dat S4-07 |
| `experience` | string ≤1000 | Results, tutoring, TA work; shown as "in the mentor's words" | Minh S4-06 / Dat S4-07 |
| `languages` | string[] ≤10 | Languages the mentor teaches in | Minh S4-06 / Dat S4-07 |
| `avatar_url` | https URL or null | Google profile photo; UI shows initials when null, never a stock face | Minh S4-05 |
| `member_since` | ISO datetime | When the mentor profile was created | Dat S4-07 |
| `track_record` | object | Aggregates of stored completed sessions only, no learner identities: `sessions_completed`, `learners_helped`, `returning_learners`, `hours_taught`, `bookings_last_30_days` | Dat S4-27/S4-28, Minh S4-35 |
| `match.max_points` | `{goal, course, availability}` | Points each signal could earn for this query (sum 100), so the card can show "30/90" | Hao S4-11 |
| `match.credential_status` | `approved` / `pending` / `not_verified_by_this_service` | Real status instead of the placeholder | Minh S4-06 / S4-16 |
| reviews | `{count, clarity, patience, punctuality}` or absent | Shown as "No reviews yet" until present | Minh S4-35 |

`PUT /api/mentors/me/profile` would accept `headline`, `experience`, `languages` (all optional) so mentor onboarding can collect them. The onboarding screen does not ask for them until the endpoint accepts them, because collecting input that is then dropped would mislead mentors.

## Requested ranking change (Hao, S4-11)
Tri's product intent (`docs/management/project_proposal.md` §3.2, `ui_design.md` Screen 2): anyone describes a need in their own words, and the description should drive the ranking. Today `course` is worth 60 of 100 points, so a description alone can reach only 40. Proposal for Hao to decide:
- Without `course`, the need can earn 90 points; with `course`, need 70 + course 20; open slots 10.
- Compare topic words only (drop filler words in English and Vietnamese), accent-insensitive ("cay" = "cây"), light plural folding ("rotations" = "rotation"); three shared topic words count as a full match.
- Also match against `headline` and `experience` once they exist.

The UI already reads `match.max_points` when present and falls back to the stored-profile-v1 weights (60/30/10) otherwise.
