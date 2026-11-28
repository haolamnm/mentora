# Tasks: mentor connections before booking
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending. Edited: Tri Le.

- [x] T1 Typed client with sample fallback (`lib/connection-api.ts`, `lib/use-connections.ts`)
- [x] T2 Discover: right swipe asks to connect; "Your requests" pile replaces "Kept for later"
- [x] T3 Shared `ConnectAction` (ask / waiting / book) on discover, profile and booking
- [x] T4 `/connections` page: mentor accept/decline/remove, learner withdraw/book; navbar link
- [x] T5 Booking shows only accepted mentors' times; connect gate for `?mentor=`
- [x] T6 Feed and profile show Book only when connected
- [x] T7 Browser checks updated (`browser_connections.py`, booking flow, discovery, PA3 booking)
- [x] T8 Contract v1 for the backend (SCRUM-107): endpoints, error codes, table + RLS proposal, booking gate, acceptance tests, proposed owners (`contracts/connections-api.md`)
- [x] T9 Backend: `/api/connections` + slot/booking enforcement (`010_connections.sql`, `features/connections/*`, `features/booking/*`, `tests/test_connections.py`), sample fallback removed from `connection-api.ts` / `use-connections.ts`, and e2e helpers/specs updated against the real API
