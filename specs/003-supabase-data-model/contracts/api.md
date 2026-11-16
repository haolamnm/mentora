# Data Foundation API Contract

**Base path**: `/api`  
**Application boundary**: Browser → Next.js → FastAPI. The browser does not query Supabase directly.  
**Identity**: Production requests use a verified Supabase Auth identity mapped by FastAPI to an internal `users.id`; the synthetic cookie is local/demo-only. The client cannot supply an actor ID.  
**Error envelope**: Existing FastAPI error contract (`detail.code`, `detail.message`). Private resources not visible to the actor return the project's non-disclosing 404 behavior.

## Existing mentor discovery (response extension)

### `GET /api/mentors`

Retain current query parameters `course`, `subject`, `level`, `goal`, `limit`, and `offset`. `course` remains an alias during client migration; new filters use canonical subject, teaching-level, and area identifiers or approved aliases.

Only published profiles with approved source review are returned. Existing result fields remain available. Extend each result with:

| Field | Type | Meaning |
|---|---|---|
| `profile_id` | UUID string | Stable profile identifier, including unclaimed imports. |
| `user_id` | string or null | Existing internal user ID; null while an imported profile is unclaimed. |
| `name` | string | Public tutor name. |
| `subjects`, `levels`, `areas` | string arrays | Canonical display labels. |
| `is_imported` | boolean | True when `mentor_profiles.origin` is `external`; source identifiers remain private. |
| `is_verified` | boolean | True only for a claimed, approved profile. |
| `delivery_mode` | `online`, `offline`, `both`, or null | Null when the source did not establish a mode. |

Keep the existing `match` shape for the connected `/learn` client. The `user_id` nullability change requires the frontend type and consumers to deploy with the API update. Do not return source URL, source ID, roster data, claim evidence, exact class addresses, or internal review notes. Use `profile_id` for stable UI identity.

## Class requests

### `GET /api/classes`

Optional filters: `subject`, `level`, `area`, `delivery_mode`, `limit`, `offset`. The default result set contains `open` requests only. The response includes class ID, status, subjects, levels, coarse area, delivery mode, parseable frequency/duration, and safe schedule summary. It excludes exact address, raw student context, detailed requirements, and source URL.

### `GET /api/classes/{class_id}/private`

Returns exact address and private class details only to an administrator, the requesting account, or the tutor assigned to the class. Other actors receive 404. An open imported request with no requester has no public private-details access.

## Applications and profile claims

### `POST /api/classes/{class_id}/applications`

Requires the mentor role and a claimed tutor profile owned by the current user. The request may include a bounded application note. The server derives the applicant from the verified request identity. Create one current application per class/profile pair. Reject assigned classes and duplicate active applications with a stable conflict code.

### `POST /api/tutor-profiles/{profile_id}/claims`

Creates a pending claim for the current account. No account ID or evidence document is accepted from the browser. A claim remains pending until an administrator verifies it.

### `POST /api/admin/tutor-profile-claims/{claim_id}/decision`

Administrator-only. Accept or reject a pending claim. Acceptance sets the profile owner and marks the claim approved in one transaction; uniqueness prevents a profile or account from being claimed twice.

### `POST /api/classes/{class_id}/applications/{application_id}/decision`

Administrator or verified requester only. Accepting an application locks the class, marks one application accepted, closes other pending applications, and marks the class assigned atomically.

### `POST /api/admin/catalogue-aliases`

Administrator-only. Accepts a catalogue kind (`subject`, `level`, or `area`), the canonical target ID, and an alias label. The server normalizes case, spacing, and diacritics, rejects an alias already bound to a different target, and makes the alias available to future imports.

## Resources

### `GET /api/resources`

Returns only approved, published resources. Supports subject and level filters. No roster or private import metadata is returned.

### `POST /api/resources`

Requires an authenticated contributor. Accepts title, note, and an external URL with optional subject/level classifications. New resources start pending review. The client cannot set contributor ID, object key, review state, or publication state. R2 object references are assigned only by the server-side reviewed-resource ingestion workflow.

### `GET /api/resources/{resource_id}/download`

For an approved hosted resource, FastAPI authorizes access and returns or redirects to a short-lived R2 signed URL. Signed URLs are not persisted or logged. For an approved external-link resource, the API returns its reviewed external destination.

## Role and privacy behavior

- `learner`, `mentor`, and `admin` are independent role memberships; authorization checks membership, not a client-selected role.
- Admin-only import, roster, source URL, and issue-report data are never included in public API projections.
- Exact addresses and student details are returned only by the private class endpoint and only to permitted actors.
- R2 credentials and database connection strings are never exposed in API responses.
