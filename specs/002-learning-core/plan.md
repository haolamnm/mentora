# Implementation plan: matching and learning core
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

## Boundaries and data
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Add mentor profiles, unique booking workspace, immutable note/board versions, per-person consent, bounded/idempotent revision requests and source-linked assets. Preserve PA3 users/sessions/slots/bookings. Feature transactions run as mentora_app with RLS; initialization uses owner connection. Lock booking before workspace. Do not hold a transaction over provider calls.

Use thin typed routes, bounded Pydantic models, concrete Repository, Service Layer transactions, matching Strategy and server-only AI Adapter. Current OpenAPI describes success contracts. Stored course/token/availability ranking stays independent of AI.

Connect /learn to existing /booking rather than replacing teammates' prototype routes. Preserve stale drafts; clear private UI data before identity switching. Whiteboard uses normalized snapshots and explicit synchronization limits.

## Verification and delivery
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Run PA3 and learning tests in guarded disposable databases, including concurrent holds/saves, authorization/RLS, consent changes, provider failures, retry/rate limiting and migration preservation. Verify the dedicated optional Docker database. Run frontend lint/build and two-account Chromium rehearsal with the explicit test provider; report separately from live inference.

Update architecture/C4/deployment, pattern source mappings, contracts and evidence. Open a GitHub PR; implemented tasks can enter review. Preserve human peer approval and full-app dependencies. Do not merge or fabricate completion.
