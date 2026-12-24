# Lessons from PA1–PA4 feedback

This is our retrospective on the TA feedback for Group 09 and for other groups in the same class. Each rule says what was marked down and how this repository now prevents it. `scripts/doccheck.py` enforces the rules marked **[checked]** in CI (workflow `Docs`).

Our scores were PA1 30/30, PA2 46/60, PA3 71/90 and PA4 90/90. In PA2 and PA3, part of the deduction was a PA2 or PA3 comment that had not been fixed. The TA re-reads earlier feedback, so every comment must be closed and listed in `Changes.md`.

## How the work is read

1. **The PDF is what gets graded.**
   - Raw `**`/`####`, missing pages, Mermaid source left as text, broken Jira images and long reports without a table of contents all cost marks.
   - **[checked]** Each PDF must be built from the current Markdown, with every heading present, no raw Markdown and every image resolving.
   - `md2pdf.py` adds the contents page.
2. **Documents must match the code, and the code must match the specs.**
   - Other groups were marked down for:
     - "some specs are not followed by the code"
     - "spec does not match the code for UC-C04"
     - a free-text field where the spec promised structured tags
   - We were marked down for prototypes that differ from the spec and alt-flow counts that differ from the spec.
   - Rule: implemented behaviour is the truth. Every UC step, alt flow, field and limit is written from the merged code, and anything else is listed as *Future scope*.
3. **Alternative and exception flows matter as much as the happy path.**
   - Lost marks elsewhere: "prototype is almost only the basic flow", "booking has many exceptions (slot full, more than a week ahead)", "not just happy flow".
   - Rule: one alt flow means one spec scenario and one screenshot of the real screen.
4. **Business realism is judged against real products.**
   - Examples from other groups:
     - recording a cash-on-delivery order as *Paid*
     - no KYC process "like real PT marketplaces"
     - forcing login to see a catalogue that real sites show freely
     - no revenue model
   - Rule: compare each FG with a real tutoring marketplace (credential verification, cancel/reschedule, reminders, double-booking, no-show), and justify every deliberate difference in the vision document.
5. **Standard use cases are expected.** Sign-out, account/role management, password reset (or an explicit "Google SSO only" note), favourites, reviews, export and notifications were all called missing elsewhere. Rule: each one is either a UC or a line in the *Future scope* table with a reason.
6. **AI features need a safety and cost story.** "A single UC for an AI group is thin". Missing items were:
   - a "not a substitute" disclaimer
   - a hand-off to a human
   - history
   - a rate limit and token cost
   - moderation of AI output
   - a fallback when the AI is wrong
   - rating answers
   - which provider is used and how quotas are managed

   Rule: Meowtor and revision each get their own UC with these alt flows, and the architecture document names the provider, timeout and quota.
7. **Security is checked against market practice.** "SHA-256 for passwords is below standard" and "hard-coded Gmail app password" were both penalised. Rule: no secrets in Git (GitGuardian runs on every PR), and the architecture document says how identity and sessions are protected.

## Process evidence

8. **A human reviews every section.** **[checked]**
   - "Reviewer is not human" and "sections without who did / who reviewed" were both penalised.
   - Every report section starts with `Performed: … | Reviewed: … | Edited: …`, naming members from `docs/management/roster.toml`. AI help goes in parentheses: `Lam Chi Hao (AI-assisted)`.
   - A named reviewer must approve the PR on GitHub, otherwise the `Docs` check fails.
9. **Meetings are recorded, never left as placeholders.** **[checked]**
   - "No Sprint Planning/Scrum/Review minutes" and "team absent from the Friday meeting" were penalised.
   - Every report must state date, channel, attendees, decisions and Jira screenshots.
   - The words "not provided", "pending review" and "TBD" fail the check.
   - The course's *Weekly Reports* instructions require four meetings per sprint:
     - a Sprint Planning at the end of the sprint, for the next sprint
     - two weekly Scrum meetings in one document, recording who was present and absent, and for each member what they did, what they will do and any obstacles
     - a Sprint Review/Retrospective covering what went well, what went wrong, the problems and their causes, what to change and lessons learned
   - `scripts/package_pa4.py` refuses to build the zip until all four exist.
10. **The plan covers all sprints and details the next one.** "Sprints without dates", "Sprint 3–5 is one line", "no build plan or deliverables", "no task table with person/due/reviewer" and "Jira dates differ from the plan" were all penalised. Rule: each PA updates `project_plan.md` with a table for the next sprint (task, owner, reviewer, due date, estimate) that matches Jira.
11. **Contribution must be visible.**
    - Penalised: "Quoc, Loc, Tien, Hieu: too few commits" and "cannot tell which user is which student".
    - **[checked]** `.mailmap` maps every commit identity to the student's name and ID, so `git shortlog -sn` reads correctly.
    - Everyone commits their own work from their own account.
12. **AI usage is per member and follows the course's *AI Usage Guidelines*.** "Does not say which members used AI and which did not" was penalised.
    - Each use records:
      - tool, version and platform
      - date and hour
      - prompt
      - purpose
      - what the AI produced
      - what the student did and how they validated it
      - screenshots or chat history
    - A member who used none writes the exact no-AI declaration. A report with neither is not graded.
    - The guidelines prohibit using AI to write an entire report, even if it is edited afterwards, and falsifying the notes. So each document needs a named human who wrote or substantially rewrote it and can explain it orally.
13. **Spec Kit artifacts are submitted, complete and spec-first.**
    - Penalised: "did not submit constitution.md and the Spec Kit files", "no Spec Kit artifacts", and "a feature does not really match Spec Kit" (our PA3 booking spec was written after the code).
    - **[checked]** Every `specs/NNN-*` folder has a unique number plus `spec.md`, `plan.md` and `tasks.md`, and `constitution.md` exists.
14. **Follow the submission rules literally.**
    - Penalised: "source code not submitted (only a GitHub link)" and "no demo video for one feature".
    - `scripts/package_pa4.py` builds the zip from an allowlist and lists anything missing.
15. **Screenshots must be plentiful, focused and captioned.** Two groups were penalised for few screenshots, and another for unfocused survey screenshots with no description. Rule: one caption per screenshot, cropped to the subject.

## Lessons from other groups' PA4 feedback

Our PA4 had no deduction. These comments went to other groups in the class; we check ourselves against them.

| Comment to another group | Our check |
| --- | --- |
| The C4 diagram shows parts that do not exist: a WebSocket gateway, JWT, Redis, e-mail | Every box in the architecture document names a file or a service in use. The WebSocket to Supabase Realtime is real |
| Containers, frontend components or system boundaries are missing; external systems drawn inside | Levels 1 to 3 for backend and frontend, with the boundary; Google, Gemini and Supabase are outside |
| The AI provider is not shown | Gemini is in the context, container and deployment diagrams |
| Spec Kit was added after the code, on the day of submission; no task was ticked | Our late parts say that they are late. New features start with a specification (`specs/015-account-suspension/`) |
| `tasks.md` is not kept up to date | Ticked in the same pull request as the work |
| Passwords in the code; no README | Secrets only in environment variables, scanned on every pull request; README at the root |
| The administrator page does not look like one | Own area with tabs for credentials, resources and accounts |
| `Changes.md` does not cover the current PA or the use cases | One part per PA, one section per document |
| A planned feature is described as built, or the other way round | *Future scope* in the use cases, compared with the code at each PA |
| Data is deleted too early | Cancelled bookings, notes and decisions stay in the database |
| Automatic expiry does not tell people; a pending request cannot be withdrawn | The hold shows its remaining time. A learner can withdraw a request. Notifications are not built and are in the backlog |
| Too much red in the interface | Red is used for errors, the last minute of a hold and actions that cannot be undone |
| The demo skips parts of a feature | The demo script follows three complete journeys |
| Markdown and PDF differ; reports without PDF | **[checked]** by `doccheck.py` |
| Few commits by some members | Visible in `git shortlog`; every member presents their own part |
