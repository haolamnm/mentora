# Resource, review and moderation schema plan
Performed: Nguyen Pham Tuan Dat | Reviewed: Van Phu Duc | Edited: Lam Chi Hao (AI-assisted)

## Existing implementation extended by this ticket

- `backend/migrations/009_resources.sql` — course-tagged resource metadata, report and moderation action tables, foreign keys, uniqueness, checks, indexes and RLS. Incompatible legacy FG9 tables are renamed before current tables are created.
- `backend/migrations/009_reviews_progress.sql` — one review per booking, three rating checks, participant/completion RLS and `mentor_reputation(text)`.
- `backend/mentora/features/reviews/` and `backend/mentora/features/resources/` — service authorization and parameterized repositories.
- `backend/tests/test_reviews_progress.py` and `backend/tests/test_resources.py` — completion/duplicate/rating/reputation and resource/moderation/catalogue HTTP cases.

## Decisions

- The storage migration is additive; it does not alter PA3 booking or workspace tables.
- Review eligibility is enforced by the service and repeated in the database insert policy; a unique booking constraint prevents duplicate reviews.
- Review evidence is a score and optional comment. The reputation query returns aggregate scores only.
- Moderation is append-audited in `moderation_actions`; the current resource state remains on `resources`.

## Verification

Run the resource/review HTTP suites against the disposable PostgreSQL test database. Preserve a confirmed booking and completed workspace while applying the S4-27 migration SQL inside a rollback transaction. Record test output and any remaining limits in `docs/test/evidence/S4-27/README.md`.
