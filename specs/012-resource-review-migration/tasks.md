# Resource, review and moderation schema tasks
Performed: Nguyen Pham Tuan Dat | Reviewed: Van Phu Duc | Edited: Lam Chi Hao (AI-assisted)

| Task | Status | Evidence |
|---|---|---|
| Add course-tagged resources and moderation schema | Done | `backend/migrations/009_resources.sql` |
| Add per-booking review, score constraints and reputation query | Done | `backend/migrations/009_reviews_progress.sql` |
| Reject duplicate/ineligible reviews and validate all rating dimensions | Done | `backend/tests/test_reviews_progress.py` |
| Validate resource/report/moderation relationships and audit state | Done | `backend/tests/test_resources.py` |
| Prove migration preserves existing booking/workspace data | Not verified in current test tree | No migration-over-existing-data regression test remains; see `docs/test/evidence/S4-27/README.md` |
| Run targeted and full backend tests/static checks; record output | Done | Targeted 19 passed; full backend 174 passed; `docs/test/evidence/S4-27/README.md` |
| Review on a historical PA3 database snapshot | Not run | No historical snapshot used; see evidence limits |
| Independent peer review | Pending | Reviewer: Van Phu Duc |
