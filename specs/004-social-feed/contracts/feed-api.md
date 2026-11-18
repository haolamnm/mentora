# Contract request: study feed API
Performed: Claude Code assisting Tri Le. Reviewed: human peer review pending. Edited: Tri Le.

The `/feed` and `/mentors/<id>` screens call these endpoints (typed client: `frontend/src/lib/feed-api.ts`). Any `404` makes the UI fall back to labelled sample data, so the endpoints can land one at a time. Owner to be agreed with Hao (planner); data model belongs with Dat, auth rules with Minh. Errors use `{"detail": {"code", "message"}}`.

| Method and path | Request | Response | Rules |
| --- | --- | --- | --- |
| `GET /api/feed?before=<iso>&limit=20&author=<user_id>` | — | `{items: Post[], next_before: iso \| null}` | Signed in. Newest first. `author` filters to one person (profile page). |
| `POST /api/posts` | `{kind, body, tags}` | `Post` (201) | `kind`: learners only `question`; mentors `question`, `offer`, `tip`. `body` 1–2,000 chars; ≤5 tags of 1–30 chars, leading `#` stripped. |
| `DELETE /api/posts/{id}` | — | `{removed: true}` | Author only (404 otherwise). Soft delete. |
| `PUT /api/posts/{id}/helpful` | `{helpful: bool}` | `{helpful_count, helped_by_me}` | One mark per user per post; idempotent. |
| `GET /api/posts/{id}/replies` | — | `Reply[]` oldest first | Signed in. |
| `POST /api/posts/{id}/replies` | `{body}` 1–1,000 chars | `Reply[]` (201) | Signed in. |
| `DELETE /api/replies/{id}` | — | `{removed: true}` | Author only. |
| `GET /api/mentors/{id}` | — | one `GET /api/mentors` item (no `match`) | Published profiles only; already planned in S4-06 (Minh). |

```ts
type Author = { id: string; name: string; role: "learner" | "mentor"; headline: string; avatar_url: string | null };
type Post = {
  id: string; kind: "question" | "offer" | "tip"; body: string; tags: string[]; created_at: string;
  author: Author; helpful_count: number; helped_by_me: boolean; reply_count: number; mine: boolean;
  /** For mentor offers: the mentor's next free slot, read live (never a slot that is taken). */
  next_open: { slot_id: string; starts_at: string; ends_at: string } | null;
};
type Reply = { id: string; post_id: string; body: string; created_at: string; author: Author; mine: boolean };
```

Privacy and safety: only signed-in users read or write; text is rendered as text; aggregates (`helpful_count`, `reply_count`) never reveal who reacted; moderation by administrators can later hide posts (S4-34).
