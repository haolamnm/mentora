# S4-08 / SCRUM-60 — Mentor search repository query evidence

Owner: Dat Nguyen · Reviewer: Van Phu Duc (pending review) · Edited by: Dat Nguyen

Checked: 2026-11-18. This record uses existing implementation and test files only; no `.py` source was changed.

## Existing implementation

- `LearningRepository.mentors` in `backend/mentora/features/learning/repository.py` uses parameterized SQL, returns published mentor profiles only, and filters by course, subject and level.
- `available_slots` is derived with `mentor_open_slot_count`; `StoredProfileStrategy` uses availability as a ranking signal. The repository does not filter out mentors with no open slots.
- `LearningService.discover` ranks fetched rows, then applies `offset`/`limit` in Python. SQL does not contain `LIMIT`/`OFFSET` or a total-count query.
- The current API has no rating filter/sort parameter. Match values are labelled as relevance points, not a success probability.

## Existing test coverage

`test_profile_ownership_discovery_filters_and_relevance` in `backend/tests/test_learning.py` verifies matching course, unknown course/subject, level filtering, empty pagination page, maximum limit validation, unpublished-profile exclusion and deterministic relevance output.

Commands run from `backend/`:

```powershell
uv run pytest -q tests/test_learning.py -k profile_ownership_discovery_filters_and_relevance
uv run pytest -q tests/test_migrate.py tests/test_workspace_sync.py tests/test_learning.py
```

Results: focused discovery case **1 passed, 34 deselected**; combined migration/workspace/learning suite **43 passed**, each run with 1 Starlette/httpx deprecation warning.

## Acceptance gaps

- Availability is included in ranking but is not a filter for mentors with open slots.
- Pagination occurs after loading/ranking rows in memory, not in SQL; total is the fetched matching-row count.
- Rating filter/sort is absent; no no-op query behavior is tested.
- There is no dedicated S4-08 evidence for query plans or SQL-level pagination. Reviewer and Jira evidence update remain pending.
