# Feature flows and UI design

Parent: [Master plan](../MASTER_PLAN.md). These scenarios describe intended behavior; the current six-route app is a prototype. Map each scenario to an actual use-case specification, API contract and tests before marking it done.

## Flow 1: account and onboarding

Visitor opens app → chooses sign-in → authenticates → returns to app → completes name, role capabilities and required profile → reaches home. Mentor adds teaching scope and subjects. If authentication fails or expires, explain recovery and preserve non-sensitive draft input. An authenticated user without a profile is routed to onboarding, not an empty broken screen. Test both roles, both capabilities on one account, keyboard and mobile layouts.

## Flow 2: publish availability and discover

Mentor fills profile → selects subject → sets timezone and future slots → publishes. Learner enters a subject or filter → sees cards → opens details → selects an available slot. Search needs loading, no results, invalid filters and server error states. Show subject and actual availability; use honest language for verification and matching. Test filtering and overlapping slots, including concurrent slot creation.

## Flow 3: hold and book

From mentor detail, learner chooses a slot → server checks availability and returns a hold with expiry → learner writes study brief → confirms → receives booking details. UI displays remaining time using the server expiry and refreshes status after reconnect. If another learner wins, show an actionable unavailable state. If time expires, allow selection again; do not confirm based on local clock. Confirmation retries return a consistent result. Participants can see booking and policy-permitted cancellation. Verify concurrency with two separate clients and database transactions.

## Flow 4: study together

Participant opens a confirmed booking → enters session → views and edits notes → saves or sees synchronized updates according to the agreed implementation → completes session. Show connection and save status and any conflict requiring action; preserve unsaved text when possible. Deny nonparticipants. Decide live editing requirements before selecting a technology. Whiteboard is a stretch goal and must not be implied by a static canvas.

## Flow 5: review and retention

After a session, participant requests a study aid → sees pending state → reviews generated summary/flashcards → retries if generation fails. Show AI provenance, source context and potential inaccuracy; do not portray static tips as a live model response. Eligible participant submits a review once, with validation and a confirmation. AI is an assistant; the mentor remains the instructor.

## Design system and screen inventory

The existing UI specification and CSS disagree on color and fonts. Conduct a short design review and record the selected tokens in the UI implementation and specification. Define semantic tokens (background, surface, text, muted, primary, danger, focus), type scale, spacing, radii and breakpoints. Define primitive contracts for button, link, field, select, card, dialog, alert and status badge; each includes keyboard, focus, disabled, loading and error behavior. Avoid copying one-off styles into each route.

| Screen | Primary job | Essential states |
| --- | --- | --- |
| Sign-in/onboarding (new) | establish identity and profile | signed out, failed, incomplete, saving |
| Feed/home | orient user to next action | new user, upcoming session, empty, error |
| Discover | find mentor | loading, results, no results, error |
| Profile | read or edit a profile | own/other, incomplete, save error |
| Booking | hold and confirm a slot | available, held, conflict, expired, confirmed |
| Study room | participate and manage notes | scheduled, connected, saving, conflict, completed |
| Post-session | review AI output and submit review | pending, ready, failed, already reviewed |
| Booking management (new) | see and cancel bookings | upcoming, empty, cancellation failure |

At minimum inspect narrow and wide layouts, focus order, labels, contrast, errors and zoom. Target WCAG 2.2 AA; verify applicable criteria with manual checks and tools rather than equating a score with conformance. Keep visual decisions in one documented token source and ensure the implementation and UI specification agree.
