# Final demo script (15 minutes)

A draft for the team to confirm. Speakers follow the functional groups in section 5 of the project plan; swap them if someone prefers another part. No slides are needed.

## Before the demo

```bash
uv run --project backend python scripts/setup.py
uv run --project backend python scripts/dev.py          # production build, http://127.0.0.1:3039
```

- Open four separate browser profiles: `learner-tri`, `mentor-hao`, `admin-demo`, and one signed out.
- Prepare a small PDF with a Vietnamese file name.
- Decide on Gemini. The PA4 check ended in timeouts, so test the real service the day before. If it does not answer, show the failure panel and **Study without AI**, and say that this is the designed behaviour.
- Reset nothing during the demo. If a step fails, reload the page; everything is stored.

## Timeline

| Time | Speaker | Show | Say |
| --- | --- | --- | --- |
| 0:00–1:30 | Lam Chi Hao | Landing page | The problem: students get stuck and do not know whom to ask. For high-school and university learners, Mentora finds a peer who has learned the topic. Unlike tutor listings, it also gives both a private room and revision from their own notes |
| 1:30–3:30 | Nguyen Minh Duc | **Journey 1.** Sign in; the learner describes a need in their own words | Google only, no passwords. Nobody can choose the administrator role |
| 3:30–5:30 | Le Nguyen Anh Tri | Ranked mentors with reasons; ask to connect; the mentor accepts; hold a time; confirm | The score is explainable, not an AI guess. A mentor decides who may book. The hold lasts ten minutes, and two learners can never get the same time |
| 5:30–7:30 | Nguyen Minh Duc | Study room in two browsers: notes, whiteboard, a save conflict | Both versions are kept. Nobody else can open the room |
| 7:30–9:30 | Van Phu Duc | **Journey 2.** End the session; both agree; generate revision; answer a quiz question; rate the mentor | Only the saved notes leave the server, and only with both agreements. Try "Giải giúp em bài tập về nhà": it is refused |
| 9:30–12:00 | Nguyen Pham Tuan Dat | **Journey 3.** The mentor uploads the PDF and a credential; the learner sees progress and reports the file; the administrator approves the credential, hides the file and suspends an account | Every decision needs a reason and is recorded. The suspended person is stopped at the next click |
| 12:00–14:30 | Lam Chi Hao | C4 container diagram, `specs/`, the test report | Browser, Next.js, FastAPI, PostgreSQL. One spec, plan and task list per feature. 128 test cases found ten defects, for example Vietnamese file names |
| 14:30–15:00 | All | — | Questions |

## Likely questions

| Question | Where the answer is |
| --- | --- |
| How do you prevent double booking? | `backend/mentora/features/booking/service.py`: a row lock, plus a unique index; TC-03-04 |
| What if the AI is wrong? | It is labelled as a suggestion to review with the mentor; the output is validated and tied to a note version; TC-14-05 |
| How do you protect minors? | Sign-in to see mentors, mentor approval before booking, suspension; UC-12, UC-16 |
| What did Spec Kit miss? | Section 2 of `docs/test/test_cases.md` |
