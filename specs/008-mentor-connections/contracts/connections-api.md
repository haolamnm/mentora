# Contract request: mentor connections API
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending. Edited: Tri Le.

Typed client: `frontend/src/lib/connection-api.ts`. A `404`/`405` from `GET /api/connections` switches the UI to labelled sample data kept in the browser, so the backend can land without UI changes. Owner to be agreed with Hao (planner); booking enforcement belongs with the booking owner. Errors use `{"detail": {"code", "message"}}`.

| Method and path | Request | Response | Rules |
| --- | --- | --- | --- |
| `GET /api/connections` | — | `Connection[]` newest first | Signed in. Learner: requests they sent. Mentor: requests they received. |
| `POST /api/connections` | `{mentor_id, message, course}` | `Connection` (201) | Learner only; mentor must be published. Returns the live request if one exists. |
| `POST /api/connections/{id}/accept` | — | `Connection` | The named mentor only, while `pending`. |
| `POST /api/connections/{id}/decline` | — | `Connection` | The named mentor only, while `pending`. |
| `DELETE /api/connections/{id}` | — | `204` | Learner withdraws, or either side ends an accepted connection. Confirmed bookings stay. |

```ts
type Person = { id: string; name: string; avatar_url: string | null };
type Connection = {
  id: string; learner: Person; mentor: Person;
  status: "pending" | "accepted" | "declined";
  message: string;   // learner's need, ≤ 500 chars
  course: string;    // optional course code
  created_at: string; responded_at: string | null;
};
```

Booking changes needed for real enforcement: `GET /api/slots` filters learners to accepted mentors; `hold` and `POST /api/bookings` return `403 not_connected` (or 404) otherwise.
