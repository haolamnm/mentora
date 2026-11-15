# Implementation plan: connected sign-in, onboarding and discovery screens
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

## Approach
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

Client–Server boundary as in the SAD: the Next.js client calls the FastAPI server through the same-origin `/api` rewrite and holds no authority over identity, ranking or eligibility.

| Layer | Files | Responsibility |
| --- | --- | --- |
| API clients | `ui-prototype/src/lib/learning-api.ts` (adds `ApiError` with status/code), `src/lib/session.ts`, `src/lib/discovery-api.ts`, `src/lib/onboarding.ts` | Typed calls, error mapping, safe return paths, URL ↔ filter mapping, client-side validation |
| Reusable components | `src/components/discovery/{DiscoveryFilters,MentorResultCard,MentorProfilePanel}.tsx`, `discovery.module.css`; `src/components/auth/auth.module.css` | Result list, profile/explanation panel, filter form |
| Screens | `src/app/login`, `src/app/onboarding`, `src/app/discover` | UC-01 and UC-02/06 flows and states |
| Shell | `src/components/Navbar.tsx`, `src/components/MeowtorCopilot.tsx` | Server-reported account + sign out on connected screens; hide canned copilot there |

Key decisions:
1. **Fail honestly when S4-05 is missing.** `404` on auth endpoints maps to "not available yet" rather than a fallback identity.
2. **URL is the discovery state.** Filters are written with `history.replaceState`, so refresh and back/forward reproduce the stored-data query.
3. **Accessible by default.** Native form controls, labelled fields, `role=alert`/`status` live regions, keyboard-selectable results (Enter/Space), visible focus, reduced-motion support.
4. **Visual language: the study desk.** Ruled paper (`#F7F9FC`), navy ink (`#18223B`), pen blue for actions (`#2346D5`) and highlighter yellow (`#FFE45C`) in one typeface, Be Vietnam Pro, which covers Vietnamese diacritics. Mentors are drawn as index cards with their course codes as tabs. Words matched from the learner's goal are highlighted in the bio, and the relevance meter shows the course, goal and availability points that make up the score (out of 100). The only non-interactive motion is the login flashcard settling once on load, and it respects reduced motion. `/booking` and `/learn` adopt this system in S4-13/S4-14.

## Verification
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending (Nguyen Minh Duc). Edited: Tri Le.

- `bun run lint`, `bun run build` in `ui-prototype/`.
- `backend/tests/browser_discovery_auth.py`: 12 real-browser steps against API + PostgreSQL + Next (see [tasks](tasks.md) and `docs/pa4-implementation/verification.md`).
- Existing backend suite (`uv run pytest`) unchanged and passing.
