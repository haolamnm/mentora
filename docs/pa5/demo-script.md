# Final demo script (15 minutes)

Speakers follow the functional groups in section 2 of the project plan. No slides are needed. Everybody speaks with their own voice, live and in the video; no AI voice or AI video.

**Language.** The brief asks for English documents and does not name a language for the demo. Our proposal: speak Vietnamese, keep the product and the diagrams in English, and add English subtitles to the video. Ask the lecturer before recording.

## Before the demo

```bash
uv run --project backend python scripts/setup.py
uv run --project backend python scripts/demo_day.py     # fresh demo data, production build, http://127.0.0.1:3039
```

`demo_day.py` makes its own database each time, so every rehearsal starts from the same state: four mentors, one with checked grades; one claim that waits for the administrator; three posts. `learner-tri` has no connection yet. `learner-minh` has two finished sessions with `mentor-hao`; in the one named *Homework question*, the AI refuses the request.

- Open four separate browser profiles: `learner-tri`, `mentor-hao`, `admin-demo` and `learner-minh`. Zoom 110 %.
- Prepare a small PDF with a Vietnamese file name.
- Try the real Gemini service on the same day. `gemini-3.5-flash-lite` answered in a few seconds on 24 December; `gemini-3.8-flash` was overloaded. Set `MENTORA_AI_MODEL` in `backend/.env`. If it fails, show the message and **Study without AI**, and say that this is the designed behaviour.
- Keep the hosted address open in a tab, already loaded: the first request after a pause takes about eight seconds.
- If a step fails, reload the page. Everything is stored.

## Timeline

| Time | Speaker | Show | Say |
| --- | --- | --- | --- |
| 0:00–1:30 | Lam Chi Hao | Landing page | The problem: students get stuck and do not know whom to ask. Mentora finds a peer who has learned the topic, for school and university learners. Unlike tutor listings, it also gives both a private room and revision from their own notes |
| 1:30–3:30 | Nguyen Minh Duc | **Journey 1.** Sign in; the learner describes a need in their own words; the mentor's checked grades | Google only, no passwords. Nobody can choose the administrator role |
| 3:30–6:00 | Le Nguyen Anh Tri | Ranked mentors with reasons; compare; ask to connect; the mentor accepts; hold a time; confirm | The score is explainable, not an AI guess. The mentor decides who may book. The hold lasts ten minutes, and two learners never get the same time |
| 6:00–8:00 | Nguyen Minh Duc | Study room in two browsers: notes, whiteboard, a save conflict | Both versions are kept. Nobody else can open the room |
| 8:00–10:15 | Van Phu Duc | **Journey 2.** End the session; both agree; generate revision; answer a quiz question; rate the mentor | Only the saved notes leave the server, and only after both agree. Try "Giải giúp em bài tập về nhà": it is refused |
| 10:15–12:30 | Nguyen Pham Tuan Dat | **Journey 3.** The feed; the mentor uploads the PDF; the learner sees progress and reports the file; the administrator hides it and suspends an account | Every decision needs a reason and is recorded. The suspended person is stopped at the next click |
| 12:30–15:00 | Lam Chi Hao | C4 containers, hosting, `specs/`, the test report | See below |

The live part is 11 minutes (1:30–12:30), inside the 10–12 minutes of the brief.

## Technical overview (2:30)

| Topic | Say | Show |
| --- | --- | --- |
| Architecture | Client–server. Next.js in the browser, one FastAPI server, one PostgreSQL database that all groups share. The server has three layers: route, service, repository | Section 4 and 8.1 of the architecture document |
| Hosting | One Vercel project runs both the website and the API under one address. Supabase gives the database, Google sign-in and files. A merge to `main` is deployed automatically | Section 7, then the hosted address |
| Spec Kit | One folder per feature: specification, plan, tasks. The final scenarios in each specification are the tests we ran | `specs/006-workspace-sync/spec.md` |
| Quality | 130 test cases over 16 use cases, plus load, stress, recovery and accessibility tests. They found 16 defects, for example Vietnamese file names | `docs/test/test_reports.md` |

## Rehearsal

1. Each member practises their part alone until it fits the time.
2. One rehearsal together, with the clock and without stopping. Write down every hesitation.
3. Record the second rehearsal. Screen 1920 × 1080, one microphone per person, notifications off. Record each part separately if a take fails, and join the parts.
4. Watch it once with somebody from outside the team. Can they say what the product does after two minutes?

## Likely questions

| Question | Who answers | Where the answer is |
| --- | --- | --- |
| How do you prevent double booking? | Le Nguyen Anh Tri | A row lock and a unique index: `features/booking/service.py`; TC-03-04, NT-04 |
| Why can I not sign in with an email and password? | Nguyen Minh Duc | Google only; we store no passwords |
| What if the AI is wrong? | Van Phu Duc | It is a suggestion to review with the mentor; the output is checked and tied to a note version; TC-14-05 |
| How do you protect minors? | Nguyen Pham Tuan Dat | Sign-in to see mentors, the mentor's approval, suspension; UC-12, UC-16 |
| Which architecture pattern is it? | Lam Chi Hao | Client–server with a shared repository, layered inside; section 8.1 |
| What did Spec Kit and AI miss? | Any member | Section 2 of `docs/test/test_cases.md` |
| What would you build next? | Any member | Reminders and mentor cancellation: the product backlog in Jira |
