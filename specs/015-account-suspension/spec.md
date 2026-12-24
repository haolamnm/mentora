# Feature Specification: Account suspension (FG1, UC-16)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Feature Branch**: `feat/pa5-final`

**Created**: 2026-12-24

**Status**: Implemented

**Input**: `docs/requirements/use_cases.md` §3.3 (PA4) planned an administrator screen for suspension in PA5. The sign-in page already had a message for a suspended account that no account could reach.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Stop an account from being used (Priority: P1)

An administrator suspends a learner or mentor who breaks the rules, with a written reason.

**Why this priority**: Mentora serves high-school students. The team must be able to stop a harmful account at once.

**Independent Test**: Suspend a signed-in learner and reload their page.

**Acceptance Scenarios**:

1. **Given** a learner with an open session, **When** an administrator suspends them, **Then** their next request answers 403 `suspended` and the browser shows the reason on the sign-in page.
2. **Given** a suspended account, **When** the person signs in with Google or a demo account, **Then** no session is opened.
3. **Given** a future confirmed session and a held time, **When** either participant is suspended, **Then** the session is cancelled and the hold is released.
4. **Given** a completed session, **When** the mentor is suspended, **Then** the learner still reads the notes and keeps the study hours.
5. **Given** a suspended mentor, **When** a learner searches, opens the profile, asks to connect, holds or confirms, **Then** the mentor is not found.

### User Story 2 - Restore an account (Priority: P2)

An administrator reverses a suspension, with a written reason.

**Why this priority**: Decisions can be wrong, and an appeal needs a way back.

**Independent Test**: Suspend, restore, then sign in.

**Acceptance Scenarios**:

1. **Given** a suspended account, **When** it is restored, **Then** the person can use Mentora again and cancelled sessions stay cancelled.

### Edge Cases

- A learner confirms a booking while the mentor is being suspended: no confirmed session remains.
- An administrator account, including the administrator's own: 403 `admin_protected`.
- The account is already in the requested state: 409 `no_change`, and no audit record is added.
- A reason shorter than 3 or longer than 1,000 characters: 422.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Only administrators MUST be able to list accounts and change their status.
- **FR-002**: A suspension MUST apply to every session of the account on its next request.
- **FR-003**: The status change, the cancellations and the audit record MUST succeed or fail together.
- **FR-004**: Every change MUST store the account, the action, the reason, the administrator and the time.
- **FR-005**: Profiles, open times, posts and replies of a suspended person MUST be hidden.
- **FR-006**: Completed sessions, notes and reviews MUST be kept.

### Key Entities

- **Account status**: `users.suspended_at`; empty means active.
- **Account action**: one audit record per suspension or restoration.

## Success Criteria *(mandatory)*

- **SC-001**: `backend/tests/test_accounts.py` passes, including five rounds of a simultaneous confirmation and suspension.
- **SC-002**: The system test cases TC-16-01 to TC-16-07 pass.

## Out of scope

- **Role changes.** Bookings, reviews and profiles belong to the role that created them; changing a role would leave them without a valid owner.
- Time-limited suspensions, messages to the other participant, and removal of single posts.
- Resources uploaded by a suspended mentor stay visible. An administrator decides on each file under UC-11.
