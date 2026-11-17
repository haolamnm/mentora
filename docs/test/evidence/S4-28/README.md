# S4-28 / SCRUM-80 — Progress aggregation evidence

Owner: Dat Nguyen · Reviewer: Van Phu Duc (pending review) · Edited by: Dat Nguyen

Checked: 2026-11-18. This evidence is based on the existing progress implementation, tests and S4-39 browser/API evidence. No implementation or test source was changed for this update.

## Existing implementation

- `backend/mentora/features/progress/api.py` exposes authenticated `GET /api/progress`.
- `backend/mentora/features/progress/service.py` sets the caller identity with `act_as`, calculates hours from slot timestamps, returns sorted unique topics, counts revision assets, and states that confidence is not a mastery proof.
- `backend/mentora/features/progress/repository.py` selects confirmed bookings with completed workspaces for which the authenticated user is learner or mentor; its revision query joins stored assets through workspaces to confirmed bookings owned by that participant.
- `backend/mentora/features/progress/models.py` defines the response fields: role, completed sessions, study hours, topics, revision assets and scope.

## Formulas and privacy scope

- Completed count: number of confirmed bookings joined to a workspace with `completed_at IS NOT NULL` where the authenticated user is either booking participant.
- Study hours: sum of `ends_at - starts_at` for those sessions, converted to hours and rounded to 2 decimal places. These are scheduled slot durations; actual attendance time is not recorded.
- Topics: distinct topics from counted sessions, sorted alphabetically. Repeated topics and chronological order are collapsed, so this field is a topic summary rather than an event-by-event history.
- Revision activity: count of persisted `revision_assets` joined through a workspace to a confirmed booking where the user is learner or mentor. The current query does not additionally require `completed_at` for the revision-assets join.
- Privacy: caller identity comes from the authenticated session, not a request-supplied learner ID. The service calls `act_as` and repository parameters use the authenticated ID; database RLS applies to private rows.
- No confidence score is returned. The response scope string explicitly says confidence is not a mastery proof.

## Existing verification

Command run from `backend/`:

```powershell
uv run pytest -q tests/test_reviews_progress.py
```

Result: **6 passed**, 1 Starlette/httpx deprecation warning, 7.36s.

The existing `test_progress_counts_completed_sessions_and_excludes_cancelled` verifies:

- initially no completed session is counted;
- one completed fixture returns one session, 1.0 scheduled hour, its topic and zero revision assets;
- a cancelled booking does not increase completed count;
- another learner sees zero completed sessions;
- the mentor participant sees their session summary;
- the scope string says confidence is not a mastery proof.

Additional existing API/browser evidence is in `docs/test/evidence/S4-39/README.md` and `probe.json`: one completed session, 1 study hour, one topic, zero revision assets, and persisted progress after reload. The progress API page itself is listed as unavailable in that evidence.

## Acceptance gaps

- No existing test seeds a positive revision-asset count and checks its aggregate.
- The tests check an empty completed-session count, but do not assert every field of the full empty response.
- `topics` is a sorted unique summary; if UC-05/09 requires chronological event history with repeats, the current response does not prove that requirement.
- No UI page/browser progress flow is available; evidence is API-level.
- Human review by Van Phu Duc and Jira status/evidence update remain pending. No commit or push was made.
