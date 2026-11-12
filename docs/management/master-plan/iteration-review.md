# Three-round planning review and final-scope map

Parent: [Master plan](../MASTER_PLAN.md). Completed 12 November 2026. These are planning iterations and research findings, not implementation or test results. Hao confirmed in this review that diagnostic intake, quizzes, Koban rewards, resources and admin moderation stay in final scope, prioritized by sprint; only the learner reviews the mentor. Whiteboard and advanced matching remain previously agreed stretch goals. Course obligations and TA feedback still govern submission acceptance.

## Round 1 — expand correctness, research, fix, narrow

Expanded booking from one-slot uniqueness into cross-mentor learner collisions, retry semantics, delayed expiry and identity status. Checked PostgreSQL time/locking and Supabase server auth guidance. Corrected the plan to persist holds rather than retain locks, sample wall time after locking and distinguish token verification from revocation/account status. Narrowed the first implementation to explicit slots and one-to-one bookings. See the round-one section of [architecture/data](architecture-and-data.md). Hao owns the booking use case, Dat the constraints and concurrency verification, Duc the identity integration.

## Round 2 — expand recovery, research, fix, narrow

Expanded collaboration and AI into disconnect, restart, duplicate requests, stale notes and failed generation scenarios. Checked Yjs, Gemini structured output and FastAPI deployment guidance. Corrected the plan to complete sessions independently of AI and attach artifacts to a notes version; added collaboration persistence/auth checks and a deployment smoke pass. Narrowed the first AI output to summary plus flashcards, while retaining other outputs for subsequent tasks. See [flows/UI](flows-and-ui.md) and [delivery](delivery-and-quality.md). Duc leads session integration, Hao AI, Tri UI, Dat integration tests and Duc Van evidence.

## Round 3 — expand scope coverage, research, fix, narrow

Compared all ten proposal groups and eleven use cases against the previously smaller backlog. Found missing explicit implementation owners for intake, quizzes, Koban, resource storage and admin moderation. Checked PostgreSQL partial uniqueness, Playwright retry/reporting and W3C target-size guidance. Asked Hao about final scope and review eligibility; incorporated his answers. Narrowed execution into dependency-based waves below, while keeping the agreed final features visible. Added C tasks so the second slice cannot silently become the whole final product.

## Ten functional groups and completion evidence

Names follow [proposal §3](../project_proposal.md); these groups differ from internal subsystem IDs F0–F9. A group is done only when its agreed end-to-end behavior is implemented and demonstrated.

| Proposal group | Lead / reviewer | Work and evidence |
| --- | --- | --- |
| 1 Account and roles | Nguyen Minh Duc / Hao | A06/A14; login, onboarding, suspension and denied-access cases |
| 2 Discovery and matching | Tri / Duc | A10/A11; real filtered search and mentor detail; advanced semantic scoring stretch |
| 3 Booking and scheduling | Hao / Dat | A12/A13/A15; hold/confirm, learner and mentor conflicts, expiry and retry |
| 4 Shared workspace | Duc / Hao | B01–B04; participant-only notes and agreed collaboration semantics; whiteboard stretch |
| 5 AI diagnostic intake | Hao / Duc | C01; learner goals and supplied context yield a structured mentor-facing brief; human edits allowed |
| 6 Concept synthesis | Hao / Tri | B05/B07; session notes produce version-linked summary, failure/retry demonstrated |
| 7 Quiz and flashcards | Hao / Dat | B05 plus C02; saved decks and quiz attempts with checked answer logic |
| 8 Ratings, badges and Koban | Dat / Duc Van | C03; learner-only review, transparent derived reputation, idempotent reward ledger |
| 9 Resource repository | Dat / Hao | C04; permitted mentor upload, authorized learner access, file limits and deletion behavior |
| 10 Verification and moderation | Duc Van / Hao | C05; admin-only credential decision and content action with reason and audit evidence |

UC-09 study progress is additionally mapped to C06; do not lose it because the proposal group names omit a dedicated analytics group. Exact reputation, reward and moderation rules still require short decisions before coding.

## Remaining implementation tasks

| ID | Owner / reviewer | Specification and acceptance | Dependency |
| --- | --- | --- | --- |
| C01 | Hao / Duc | Define intake schema and input minimization; generate/edit/save brief; test empty input, timeout and permissions; booking can use a manual brief if AI fails | A06/A12 contracts and provider adapter |
| C02 | Hao / Dat | Generate bounded quiz items and persist answer keys privately; submit attempts and grade server-side; validate malformed items and duplicate attempts | B05, quiz contract |
| C03 | Dat / Duc Van | Implement learner-only review and derived rating; specify reward amount/eligibility with Hao, record append-only ledger with unique source event; retries and repeat completion cannot issue duplicate rewards | Session completion, policy decision |
| C04 | Dat / Hao | Spike selected storage access; implement allowlisted file type/size, private object keys, authorized upload/download and failed-upload cleanup; metadata must not expose private object URLs | Identity, subject catalogue and storage decision |
| C05 | Duc Van / Hao | Implement admin queue and approve/reject/hide operations with reason; server verifies admin capability; record actor/action/time; unauthorized user and repeated decision tested | Identity, credential/content lifecycle decision |
| C06 | Duc / Dat | Show completed hours and quiz-attempt progress from persisted events; define calculation, avoid claiming mastered topics without evidence; test repeated completion and empty history | Sessions, C02 |
| C07 | Tri / Duc Van | Integrate intake, quiz, rewards, resource and admin views using shared primitives; errors and role-specific navigation checked | C01–C06 contracts |
| C08 | Duc Van / Dat | Add remaining feature cases, 50-case minimum traceability and final demo script; every member demonstrates a feature; archive and hosted smoke evidence recorded | Integrated A/B/C work |

Duc Van's C05 includes actual implementation, supported by Hao on authorization. Dat's storage and reward work follow the schema/concurrency slice, rather than competing with its first checkpoint. Hao sequences C01/C02 after the shared provider adapter. Tri reuses UI primitives and can integrate reviewed contracts progressively. Reviewer workload is part of planning capacity, not free time.

## Narrowed execution waves and stop rules

1. **Agree and prepare:** A01–A05 plus contracts and unresolved policies. Confirm live sprint dates/capacity; no invented calendar commitments.
2. **First slice:** A06–A18, with early two-account integration. Stop new feature work if authorization or double-booking fails. Course evidence is collected as work proceeds.
3. **Session and first AI:** B01–B08. Decide collaboration semantics before B03; do not label conflict-detected saved notes as simultaneous live editing. Completion must work when AI fails.
4. **Complete final scope:** C01–C07, prioritized with current PA deadlines. Intake shares AI infrastructure, resource/admin work can run alongside quiz/reward work after their contracts. Reserve explicit integration and verification capacity.
5. **Final evidence:** C08, bug fixes, clean deployment smoke and full rehearsal. Stretch work starts only when required flows and evidence pass agreed acceptance.

At each wave, record remaining required tasks, realistic owner availability, open defects and evidence gaps. If capacity does not fit deadlines, escalate scope/schedule to Hao and the team; do not silently drop a required group. Use small issues and avoid enterprise ceremony beyond course needs.

## Verification corrections from research

Use eventual UI assertions for asynchronous updates; report flaky/retried tests separately rather than treating an eventual pass as proof of stability. [Playwright assertions](https://playwright.dev/docs/test-assertions) and [retry guidance](https://playwright.dev/docs/test-retries) explain the mechanisms. Constraint tests must exercise the actual database: [PostgreSQL constraints](https://www.postgresql.org/docs/18/ddl-constraints.html) describes partial unique indexes for conditional uniqueness. UI review should distinguish WCAG AA's 24 CSS pixel target criterion and exceptions from the enhanced 44-pixel criterion; larger controls can remain a project design choice. See [W3C target-size guidance](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum).

## Decisions still needed

Cancellation cutoff, simultaneous live editing, design token baseline, credential visibility before verification, reward values, quiz retry policy, storage/provider access, retention and deployment must be agreed before dependent tasks. Each unresolved decision has an implementation owner in the tables above who brings options to Hao. The plan does not imply these decisions have been made.
