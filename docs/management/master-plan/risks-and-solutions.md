# Anticipated problems, mitigations and three planning passes

Parent: [Master plan](../MASTER_PLAN.md). Sources were checked on 12 November 2026; verify the versions and limits of the actual deployed services before relying on them. These are practical options for a lab, not claims the fixes have already been built.

## Three passes

1. **Expand:** map the five owners, every core flow and its failure states; identify architecture, data, UI and PA dependencies in [team execution](team-execution.md), [architecture](architecture-and-data.md), [flows](flows-and-ui.md) and [delivery](delivery-and-quality.md).
2. **Research and correct:** use primary documentation below to challenge booking locks, overlap, identity verification, RLS, real-time synchronization, model outputs and accessibility. Replace vague claims with concrete mitigations and tests.
3. **Narrow:** make onboarding → mentor availability → discovery → booking the first working slice; session/AI/review follow. Whiteboard and advanced matching remain stretch. Assign a person and reviewer to each ready task, keep policy decisions open and make course evidence continuous. Revisit this sequence at sprint planning using real capacity and deadlines.

## Failure modes and practical responses

| Risk / trigger | Proposed response | Owner / reviewer | Check or fallback |
| --- | --- | --- | --- |
| Two learners hold the same slot | In a short transaction lock the slot row, inspect the current hold, reclaim an expired hold and write the new one; enforce active-booking uniqueness in DB. Avoid an external API call while holding the lock. | Hao / Dat | Two simultaneous connections; exactly one success. On timeout return a retryable conflict; never claim a hold was acquired. |
| Overlapping mentor slots | Use a Postgres range exclusion constraint scoped to the mentor where applicable, validate start/end and map constraint errors to UI. | Dat / Hao | Concurrent inserts and adjacent intervals; confirm extension support and migration permissions. |
| Wrong booking lock strategy | For a known slot, choose bounded waiting or NOWAIT with an explicit conflict response; do not silently treat SKIP LOCKED as proof the slot does not exist. | Hao / Dat | Exercise locked and nonexistent slots separately; document timeout and retry semantics. |
| Expired hold stays active or old request frees a newer hold | Compare server-side expiry during acquire/confirm; transition stale row in same transaction, and release only the exact matching hold/version. | Hao / Dat | Controllable-clock tests for boundary, delayed release and refresh; no background job required for correctness. |
| Time zone or daylight-saving errors | Store UTC instants and a valid IANA display zone, explicitly handle ambiguous/nonexistent local times in slot creation. | Duc / Dat | Test boundaries and two zones; show zone beside the slot. |
| Authentication works locally but authorization leaks data | Verify token signature/issuer/audience/expiry with supported libraries; specify subject-to-profile mapping. Test a second user's IDs. Privileged server access must enforce policy itself. | Duc / Hao | Invalid/expired token, changed roles and cross-user tests. Never expose service credentials in browser. |
| RLS gives false confidence | Decide whether API uses user-scoped access or privileged service role. Write an actor-resource matrix and tests for whichever paths exist; privileged paths may bypass RLS. | Dat / Hao | Run tests as each role, including anonymous and nonparticipant. |
| Live notes overwrite or reconnect loses edits | First decide required collaboration semantics. For simultaneous editing, spike a supported collaboration library/protocol with persistence and reconnect; version checks alone only detect conflicts. | Duc / Hao | Two clients editing simultaneously, disconnect/reconnect, duplicate messages, offline edits; if spike fails, report limitation and renegotiate scope rather than claim live collaboration. |
| Real-time event flood or ordering assumptions | Limit event frequency and payload, keep durable state authoritative and reconcile after reconnect. Supabase Postgres Changes performs authorization per subscriber; measure the actual two-user workload. | Duc / Dat | Simulate bursts and reconnect; record delivery/recovery, no unsupported latency promise. |
| AI returns malformed or plausible-but-wrong output | Use supported structured output and server validation, bound input/output, set timeout, handle rate limits and clearly show failure. Have users review generated material. | Hao / Tri | Schema tests plus human review of representative outputs; schema validity is not factual correctness. |
| Provider quota, unavailable model or unexpected cost | Check current plan/model availability before use; impose usage limits, inspect billing/quotas, use a clearly labeled development mock and an unavailable state. | Hao / Duc Van | Simulated timeout and rate limit; do not guarantee free usage or fake a successful AI call. |
| Sensitive student notes sent to provider | Agree consent, retention and provider data sharing before real data; minimize input, restrict logs and use synthetic demo data until settled. | Hao / Duc Van | Inspect logs and request payload; verify deletion and access policy when implemented. |
| UI looks complete but controls do nothing | Inventory all controls; wire them to real actions, disable with an explanation or remove. Show pending, empty, failure and recovery states. | Tri / Duc | Walk the core flows as fresh accounts; compare UI claims to server behavior. |
| Accessibility spec and CSS disagree | Agree tokens, keyboard focus and labels; inspect mobile and desktop, then test applicable WCAG 2.2 AA criteria. | Tri / Duc Van | Manual keyboard/zoom/contrast checks and automated aid; record failures rather than claim certification. |
| Sprint scope and PA rubric diverge | Map every required artifact and functional group to the latest brief and owner, check current Jira and dates, and escalate unresolved TA feedback. | Duc Van / Tri | Complete traceability and missing-evidence list before sprint review. |
| Integration late, one person blocked | Agree payloads early, use short-lived mock contracts, integrate one end-to-end route early and pair on blockers. | Tri / Hao | Demo an actual cross-layer path each sprint; rebalance named issues with reviewer agreement. |
| Inconsistent team member names or capacity | Confirm names, actual skills and availability at planning; map shorthand to the contract without guessing current workload. | Tri / Duc Van | Update Jira assignments only after confirmation; record handoff if reassigned. |

## Primary references

- [PostgreSQL range types and exclusion constraints](https://www.postgresql.org/docs/current/rangetypes.html) and [locking clauses](https://www.postgresql.org/docs/current/sql-select.html): overlap constraints, row locks and the limitations of SKIP LOCKED.
- [Supabase JWT guidance](https://supabase.com/docs/guides/auth/jwts) and [row-level security](https://supabase.com/docs/guides/database/postgres/row-level-security): token validation and policy boundaries.
- [Supabase Postgres Changes limitations](https://supabase.com/docs/guides/realtime/postgres-changes) and [MDN WebSocket](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket): event authorization and buffering constraints. Neither supplies a collaborative editing conflict protocol by itself.
- [Gemini structured output](https://ai.google.dev/gemini-api/docs/structured-output): supported schema subset and the need to validate semantic correctness.
- [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/): use the actual applicable success criteria; do not treat optional AAA criteria as AA requirements.
