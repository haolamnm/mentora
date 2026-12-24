# Implementation Plan: Account suspension (FG1, UC-16)
Performed: Lam Chi Hao (AI-assisted) | Reviewed: Nguyen Pham Tuan Dat | Edited: Lam Chi Hao (AI-assisted)

**Branch**: `feat/pa5-final` | **Date**: 2026-12-24 | **Spec**: [spec.md](spec.md)

## Summary

One nullable column holds the state, one append-only table holds the history. The check sits in `core/security.current_user`, the single function that turns a cookie or token into a user, so no route can forget it.

## Technical Context

**Language/Version**: Python 3.14, TypeScript (Next.js 16, React 19)

**Storage**: `backend/migrations/014_account_status.sql`: `users.suspended_at`, table `account_actions` with administrator-only policies, function `account_suspended(user_id)`

**Testing**: `backend/tests/test_accounts.py`, `test_auth.py::test_a_suspended_google_account_returns_to_login`, cases TC-16-01 to TC-16-07

## Constitution Check

| Rule (`specs/constitution.md`) | Result |
| --- | --- |
| Rule 5.1: private data under RLS | Pass. Only administrators read or add `account_actions`. |
| Rule 1.1: the human mentor is the authority | Pass. No AI takes part in the decision. |

## Decisions

- **Sessions are kept and refused, not deleted.** A deleted session would show "your session expired", which is not true. A refused one lets the page explain the suspension.
- **Lock order.** The service locks the account's future slots first and the bookings after them, the same order as UC-03. A confirmation in progress finishes first and is then cancelled, or it waits, checks the mentor again and is refused.
- **One SQL function for visibility.** The hosted database hides learners' rows in `users` from the restricted role, so a plain join would give wrong answers there. The function returns only true or false.
- **One place in the browser.** `lib/api.ts` moves a suspended person to the sign-in page from any screen.

## Project Structure

```text
backend/migrations/014_account_status.sql
backend/mentora/core/security.py                 # the check
backend/mentora/features/admin/                  # accounts, set_account_status
backend/mentora/features/{auth,booking,connections,feed,learning}/
frontend/src/app/admin/accounts/page.tsx
frontend/src/lib/account-api.ts
```
