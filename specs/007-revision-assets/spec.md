# Feature Specification: Revision Assets

**Feature Branch**: `docs/007-revision-assets`

**Created**: 2026-11-16

**Status**: Draft

**Input**: User description: "làm cho tôi chức năng revision assets" (build the revision-assets capability)

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Generate revision assets after a completed session (Priority: P1)

A learner finishes a mentoring session and wants a compact study pack from the notes they and the mentor saved. After both participants consent, the learner requests revision assets and receives a concept summary, a three-day study plan, three to five multiple-choice self-check questions, and a set of active-recall flashcards.

**Why this priority**: This is the core value of the feature. Without generation and persistence, there is no revision asset to review or reuse.

**Independent Test**: Complete a session with saved notes, record both consents, request assets, and confirm the saved asset set contains every required component linked to that saved note version.

**Acceptance Scenarios**:

1. **Given** a completed session with saved notes and both participants' consent, **When** a participant requests revision assets, **Then** the system saves one asset set containing a concept summary, a three-day plan, three to five four-option questions, and three to ten flashcards with difficulty.
2. **Given** a saved asset set, **When** the participant reloads the session, **Then** the same assets remain visible and traceable to the saved note version they came from.
3. **Given** a participant has not consented, **When** assets are requested, **Then** no notes leave the platform and the request is refused with a clear recovery path.

---

### User Story 2 - Study with the generated assets (Priority: P2)

A learner uses the saved summary, plan, questions and flashcards to revise, and can tell which saved note version produced the pack.

**Why this priority**: Generation alone is not useful; the learner must be able to consume and trust the output afterwards.

**Independent Test**: Open a saved asset set, answer or reveal each question and flashcard, and verify that the displayed content matches the stored set and its source version.

**Acceptance Scenarios**:

1. **Given** a saved asset set, **When** the learner opens it, **Then** they can read the summary and plan and reveal each question answer and flashcard.
2. **Given** a saved asset set, **When** the learner views its source label, **Then** the label identifies the saved note version and states that the content is an AI suggestion, not proof of mastery.
3. **Given** an asset set generated from an older saved version, **When** newer notes exist, **Then** the older set remains readable and is clearly marked with its original source version.

---

### User Story 3 - Recover safely from a failed or stale request (Priority: P3)

A learner requests assets but the AI service is unavailable, returns unusable content, or the notes changed before generation finished. The learner can retry without losing notes or session completion.

**Why this priority**: Failure handling protects the user's work and prevents silent data loss or fabricated content.

**Independent Test**: Force consent denial, empty or hostile notes, a stale source version, a provider timeout, malformed output and a retry; confirm notes and completion are unchanged and a valid request can still succeed.

**Acceptance Scenarios**:

1. **Given** the AI service fails or times out, **When** a participant requests assets, **Then** the request fails with a clear message and the saved notes and completion remain intact.
2. **Given** a request already succeeded, **When** the same request is submitted again, **Then** the same saved asset set is returned without generating a duplicate.
3. **Given** the saved notes changed after a request started, **When** generation finishes, **Then** the stale result is not saved and the user is asked to use the current saved version.
4. **Given** a failed request, **When** the participant retries with a fresh request, **Then** a valid provider response produces a new saved asset set.

---

### Edge Cases

- Session is confirmed but not completed; notes are saved but completion is missing.
- Notes are empty, whitespace-only, extremely long, or contain instruction-like text intended to manipulate the AI.
- One participant consents and the other does not; consent is revoked while generation is in progress.
- Notes change between the request and the provider response.
- The provider returns malformed, incomplete, refused or unsafe content.
- The provider is unavailable, slow, or returns after the user has cancelled access.
- The same request is submitted twice; two different requests run close together.
- A participant reloads, signs out, or returns in a new session.
- An outsider knows the session identifier and tries to read or generate assets.
- The session is cancelled after a workspace was created.
- A learner requests a second generation after a successful one.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST allow revision assets only for a confirmed session whose study workspace has been completed.
- **FR-002**: The system MUST require both session participants to consent before any saved note content is sent to the AI service.
- **FR-003**: The system MUST send only the selected saved note version, never an unsaved draft or unrelated session data.
- **FR-004**: The system MUST produce an asset set containing a concept summary, a three-day study plan, three to five multiple-choice questions with four distinct options and one correct answer, and three to ten flashcards with a difficulty rating.
- **FR-005**: The system MUST reject provider output that is missing required components, malformed, refused, or unsafe rather than saving partial or fabricated content.
- **FR-006**: The system MUST link every saved asset set to the exact saved note version and content identity it was generated from.
- **FR-007**: The system MUST persist asset sets so participants can read them after a page reload, a new session, or a service restart.
- **FR-008**: The system MUST make repeated submissions of the same request return the same saved asset set without generating a duplicate.
- **FR-009**: The system MUST allow a new request after a failed request, subject to abuse limits, without losing notes or completion.
- **FR-010**: The system MUST reject a request whose source version is no longer current, and MUST NOT overwrite or mislabel the newer saved notes.
- **FR-011**: The system MUST preserve saved notes and session completion when consent is denied, the provider fails, or generation is abandoned.
- **FR-012**: The system MUST deny asset reads and generation to anyone who is not a participant in the session, without revealing whether the session exists.
- **FR-013**: The system MUST prevent use of the feature after a session is cancelled or access is revoked.
- **FR-014**: The system MUST show that generated content is an AI study suggestion, not proof of mastery, and MUST NOT present it as a replacement for the mentor.
- **FR-015**: The system MUST NOT generate complete homework, exam answers or finished code that would facilitate academic dishonesty.
- **FR-016**: The system MUST NOT record or process session audio or video for this feature.
- **FR-017**: The system MUST expose clear loading, failure, retry and consent states so a participant can understand what happened and what to do next.
- **FR-018**: The system MUST prevent one participant from reading another participant's private notes or assets outside their own session.
- **FR-019**: The system MUST retain the source label for every asset set even after newer generations exist.
- **FR-020**: The system MUST keep a history of generations rather than silently replacing an earlier asset set.

### Key Entities *(include if data involved)*

- **Session**: A confirmed mentoring meeting between one learner and one mentor, with a completion state and a study workspace.
- **Saved Note Version**: An immutable snapshot of the notes and whiteboard content that a participant saved in the workspace.
- **Consent Record**: Each participant's explicit permission to send the selected saved notes for AI-assisted revision generation, including whether it is currently allowed.
- **Revision Request**: A participant's request to generate assets from one selected saved note version; it has a status and a unique request identity.
- **Revision Asset Set**: The saved result containing a summary, a three-day plan, multiple-choice questions and flashcards, linked to one saved note version and one request.
- **Participant**: The learner or mentor who owns access to the session and its saved content.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: At least 95% of eligible participants can request and see a saved asset set within 60 seconds under normal operating conditions.
- **SC-002**: 100% of saved asset sets identify the exact saved note version and content identity used to create them.
- **SC-003**: In failure testing, 100% of provider failures, consent denials, stale-source requests and malformed responses leave saved notes and session completion unchanged.
- **SC-004**: 100% of unauthorized read or generation attempts are denied without exposing whether another participant's session exists.
- **SC-005**: 100% of accepted asset sets contain every required component, or the request is rejected with a clear message.
- **SC-006**: 100% of repeated submissions of the same request return the existing saved set without creating a duplicate.
- **SC-007**: At least 90% of learners can locate their saved revision assets after a reload without support.
- **SC-008**: 0 cases send note content to the AI service without both participants' current consent.
- **SC-009**: 0 accepted asset sets present the content as proof of mastery or as a substitute for the mentor.

## Assumptions

- A completed session and at least one saved note version already exist; this feature does not create the workspace or the completion state.
- Both session participants may view saved assets. Either participant may request generation; the learner is the primary consumer.
- Generated assets are immutable in this version. Regeneration creates a new asset set rather than editing or deleting an earlier set.
- Multiple successful generations are allowed, subject to an abuse limit; each set keeps its own source label.
- The AI service may be unavailable. The product degrades with a clear failure message and retry path rather than fabricating content.
- Test and regression environments use controlled, repeatable AI responses; live AI success, quality, cost and data policy require separate authorization and verification.
- Notes remain private to the session participants and are never used for public model training.
- The feature follows the existing product rule that the human mentor remains the instructional authority.

## Out of Scope

- Live collaborative editing, presence or CRDT synchronization.
- Session audio or video recording, transcription or surveillance.
- Automatic grading, plagiarism detection or proof of learning.
- Replacing the mentor with an always-available AI tutor.
- Generating complete homework, exam answers or finished code.
- Payment, subscription or provider-cost billing flows.
- Editing or deleting an individual generated asset inside a saved set.

## Dependencies

- An existing completed session and saved note version.
- Existing participant authentication and authorization.
- Existing consent handling for AI-assisted processing.
- An authorized AI service boundary and controlled, repeatable responses for failure testing.
- Persistence for requests, consent records and saved asset sets.

## Open Decisions

- Whether an asset set may ever be edited after generation is deferred; this specification assumes no editing in the first version.
- Badge, reward or reputation effects of revision assets are not part of this feature and must be decided separately.
- The exact AI service retention period is not specified here and must be confirmed before live provider use.
