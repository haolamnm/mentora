# Resource, review and moderation schema (SCRUM-79)
Performed: Nguyen Pham Tuan Dat | Reviewed: Van Phu Duc | Edited: Lam Chi Hao (AI-assisted)

## Goal

Persist course-tagged resources, eligible session reviews and auditable resource moderation without losing existing PA3 bookings or S4-17 workspace data.

## Data rules

- A resource belongs to a mentor and a course. Its storage key is unique; file metadata is constrained to PDF and a maximum size of 50 MiB.
- A resource report references its resource and reporter. A reporter may report a resource once. Moderation actions reference the resource, optional report and deciding administrator, and retain the action, reason and timestamp.
- A review belongs to one booking and records its learner and mentor. Each of clarity, patience and punctuality is an integer from 1 to 5. Only the booking's learner may review, and only after the confirmed booking's workspace is completed.
- Reputation derives from persisted reviews: count reviews; average each rating dimension; overall is the mean of each review's three scores, averaged across reviews. Values are rounded to two decimals; an empty history returns zero values.
- Progress/activity and moderation data must not expose unrelated learner identities or review bodies to outsiders.

## Acceptance scenarios

- A second review for one booking is rejected; cancelled, incomplete, wrong-learner and wrong-role submissions are rejected.
- Rating values outside 1–5 are rejected at the API and database boundaries.
- Invalid course, resource, report and reviewer relationships fail through foreign keys or service authorization.
- Hiding/removing a resource prevents learner download; moderation decisions retain an audit record.
- Applying the migration over existing booking/workspace rows leaves those rows unchanged; migrations can be re-applied safely.
- Reputation matches known stored review values and returns zeroes when no review exists.

## Detailed specification of the final product

Written on 2026-12-24 from the merged code and the PA5 test cases. The text above is the original specification and is kept as it was, so this part documents the behaviour; it did not guide the first implementation.

### User stories

| ID | Story | Priority |
| --- | --- | --- |
| US1 | The team adds resources, reviews and moderation without losing bookings or notes that already exist. | P1 |
| US2 | The database refuses wrong data even if a check in the code is missing. | P1 |

### Functional requirements

- **FR-001**: The migration can run again without a change and without an error.
- **FR-002**: A resource is a PDF of 1 byte to 50 MB, has a unique storage key and is active, hidden or removed.
- **FR-003**: A person reports a resource once.
- **FR-004**: A booking has at most one review, with three ratings from 1 to 5.
- **FR-005**: Moderation actions are only added, never changed.
- **FR-006**: Row-level security gives each role only the rows it needs.

### Edge cases

- An existing database with bookings and rooms: all rows stay as they were.
- Two servers start at once: a lock lets one apply the migration, and the other finds it done.
- Removing a file fails in the storage: repeating the removal finishes it (SCRUM-108).

### Data

Tables: `resources`, `resource_reports`, `moderation_actions`, `courses`, `reviews`.

### Success criteria

| ID | Criterion | Checked by |
| --- | --- | --- |
| SC-001 | 0 rows changed by applying the migration again | `test_migrate.py` |
| SC-002 | 0 files left behind after a repeated removal | `test_resources.py` |
