# Feature specification: matching and persistent learning core
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Created 2026-11-15. Hao lane: SCRUM-53/54/63/64/73/74/83/84/93/94. Extends PA3 Booking without changing the constitution or claiming all nine groups complete.

## Stories and acceptance
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Learners search published mentors by course/subject/level and see reproducible evidence-based ranking. Empty filters recover; absent AI does not block search; no fabricated qualifications or probability.

Confirmation creates exactly one private workspace transactionally. Participants save notes/normalized whiteboard snapshots and reload after refresh/restart. Outsiders cannot read/write. Stale saves preserve the local draft. Cancellation closes access; completion is idempotent, preserves data and prevents editing/cancellation.

Both participants consent before selected saved notes reach a configured provider. Persist a source-version/hash-linked summary, three-day plan, 3-5 four-option MCQs and difficulty-rated flashcards. Successful request UUID retries return saved content without another call. Failure preserves notes/completion; new UUID permits retry. Mid-call consent revocation discards output. Provider absence is explicit, never a fixture fallback.

API/data contracts and actual pattern/diagram consumers support peer lanes. Unit/integration, direct RLS and real-browser tests establish this path. Live/provider quality and whole-app acceptance remain separate gates.

## Constraints and remaining scope
Performed: Codex assisting Hao Lam. Reviewed: human peer review pending. Edited: Codex.

Keep PA3 synthetic-auth disclosure. Learning data uses participant RLS plus service authorization. No audio/video recording or autonomous provider spending. Model/key configuration requires Mentora authorization.

Snapshots are an increment, not proof of WYSIWYG, presence, live CRDT or sub-100ms latency. Code/LaTeX remains source text. Matching is deterministic relevance. Real auth, reviews, analytics, resources/admin remain teammate work. Missing requirements stay open.
