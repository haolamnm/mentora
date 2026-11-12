# Delivery, quality and course evidence

Parent: [Master plan](../MASTER_PLAN.md). Recheck actual deadlines, current Jira, staff feedback and the authoritative PA briefs at each sprint. Dates and ownership in earlier historical plans are not proof of current status.

## Working agreement

During planning, choose the smallest usable vertical slice, split it into issues, establish one assignee and a distinct reviewer per issue, dependencies, dates and acceptance criteria. Create and assign issues before work. Make contracts and decisions visible before dependent work begins. Each pull request identifies behavior and verification; reviewers examine correctness and failure cases as well as style. Track blockers during Scrum, reassign only with agreement and record actual status rather than optimistic completion.

## Delivery checkpoints

1. **Baseline:** verify live backlog, schedule and team capacity; resolve scope and stack conflicts; agree contracts and development setup. Confirm existing submission evidence independently.
2. **PA3 slice:** sign in, publish mentor availability, discover and confirm a booking using persisted data. Update use-case model/specifications and changes from PA2; produce required Spec Kit feature artifacts, meeting evidence and demo. The brief sets the formal deliverable; the implementation slice is the team's chosen scope.
3. **PA4 slice:** add the agreed session and AI workflow; update changes and use cases, C4 context/container/component and deployment views to reflect real code. Review generated tests, demonstrate two functional groups end to end and provide the required narrated video.
4. **PA5:** complete agreed features and run a test plan with at least five use cases and ten cases each; review generated tests, record actual results and link failed cases to bugs with reproducible steps. Rehearse the required 15-minute live demo with every member, collect reflection and assemble the complete package.

Each PA requires its specified planning, two Scrum meetings, review, AI usage and Jira evidence; consult the original brief for exact format, dates and other submission requirements. Weekly reports must include the required full task evidence. Do not infer a missing meeting solely from absence in this checkout; locate external evidence first.

## Verification strategy

- **Unit:** domain decisions, validation and state transitions including invalid moves; keep tests independent of incidental implementation.
- **Integration:** real database migrations, authorization, booking transactions, concurrent hold/confirm, expiry and persistence; isolate test data.
- **End to end:** two real test accounts exercise discovery → booking and session → study aid; test critical failure paths and responsive UI.
- **AI:** validate schema, timeout, error and privacy handling, then review a representative set of outputs manually. Mock tests verify software behavior, not model quality.
- **Accessibility:** keyboard/focus, labels, contrast, zoom and small screens, plus automated checks where available; log findings and retest.
- **Course evidence:** link each requirement to actual artifacts, test results, meeting minutes and demo evidence. Record missing evidence and owner.

Definition of done: specified acceptance criteria pass; authorized/unauthorized and failure paths are tested as appropriate; code and relevant spec reviewed; UI states and accessibility checked; migration/setup documented; Jira updated; evidence linked; no secrets or real private notes in fixtures. Run actual project checks and record commands and results when the scaffold exists.

## Risks and decision log

| Risk | Detection | Response |
| --- | --- | --- |
| Feature scope exceeds time | slice misses a sprint checkpoint | keep whiteboard and advanced matching as stretch; replan with team |
| Booking races | concurrent integration test creates two winners | block release; correct database transaction and constraints |
| Provider unavailable or costly | timeout, quota or cost signal | show failure; disable feature or use clearly labeled development mock |
| Notes overwrite each other | simultaneous edits/reconnect test fails | block collaboration claim; implement agreed conflict protocol |
| Plans, code and rubric drift | review finds conflicting behavior or missing evidence | update current documents and traceability; preserve historical submissions |
| Unclear policy or minors' data | consent/retention decision absent | use synthetic data until policy and sharing are agreed |

Record decisions with date, decision maker, options, rationale, impact and links. Open items include functional-group scope and dates, backend versions and hosting, cancellation policy, simultaneous editing, verification/moderation, token baseline, and data retention/consent. Ask the owner when a decision is needed; do not silently treat an assumption as approval.

## Round 2 deployment refinement

Use one verified local setup and one selected demo environment first. Hao owns the API/hosting feasibility check; Dat verifies migrations and persistent storage; Duc checks login redirects and permissions in the hosted environment; Tri verifies browser configuration and UI errors; Duc Van records the smoke results. Run migrations as a controlled step, not independently in every worker startup. Process-local variables cannot enforce shared booking or generation state across workers. These deployment concerns follow the [FastAPI deployment concepts](https://fastapi.tiangolo.com/deployment/concepts/); exact hosting, versions and costs remain unselected until checked.

Deployment exit checks: fresh sign-in redirect works, authorized calls reach the API over HTTPS, CORS allows only intended origins, refresh and logout behave as specified, migrations match the running build, notes survive restart and generated errors remain understandable. Preserve a known-good revision and synthetic demo dataset with reset instructions. A local fallback can support rehearsal if hosting fails, but does not satisfy a course requirement for public deployment if one applies.
