# Audit against the course topics

Done by Lam Chi Hao with Claude Code on 2026-12-24. For each topic: what the course expects, where Mentora shows it, and what is still weak. Working file, not part of the package.

| Topic | Where to look | State | Open or repaired |
| --- | --- | --- | --- |
| Software ethics | Vision §6.4 | Added in PA5 | Rules for learners under 18 added (vision §6.5). They need a school before they can be used |
| Process model | Plan §1.3 | Added: comparison and choice of Scrum | — |
| Agile and Scrum | Plan §1.3, §5; weekly reports; Jira | Sprint 5 entered in Jira late, and each ticket says so; tickets carry their functional group as label; weekly report for Sprint 5 | The review and retrospective are still to be held |
| Requirements | Vision; use cases §3.5 (25 user stories) | Complete for 9 groups and 16 use cases | — |
| Non-functional requirements | Vision §6 | Measured for the first time in PA5; backup and restore tested (NT-11) | Hosted search is too slow (3.8 s). Cause found and repaired in `vercel.json`; measure again after the merge |
| Use-case model | Use cases §3.1, §3.4 | One diagram per functional group; include and extend explained | — |
| System models | Use case (use cases §3), context and components (C4), data (architecture §11), state (test plan §3.4), activity (user flows §2), sequence (architecture §8.3) | Complete | — |
| Architecture patterns | Architecture §8.1 | Added: client–server and repository, layered inside; why not MVC or pipe and filter | — |
| Design patterns | Architecture §8.2 | Matches the code | — |
| UI and UX | `ui_design.md`; NT-08, NT-09 | One new defect found and fixed (BUG-15) | See *User testing* |
| Specifications (Spec Kit) | 15 folders in `specs/` | User stories, requirements, edge cases, data and executed scenarios added to the thin ones | Several were completed after the code. This is history and cannot be repaired; the files say so |
| Development testing | Test plan §3.1 | Unit, component, integration and property tests; in CI | — |
| Release testing | Test report §2 and §3 | System, performance, load, stress, endurance, recovery, browsers, accessibility | Six more kinds of notes tested with the real Gemini (NT-12) |
| User testing | Test plan §9 | Protocol ready | Alpha, beta and acceptance need people from outside the team |
| Project management | Plan §2, §3.3, §3.4, §7 | Staffing, Gantt chart, milestones, risks with monitoring | — |
| Reproducibility | README, `compose.yaml`, lock files, pinned CI | One command starts the product; one command repeats the tests | — |
| Maintainability | One package per group, `AGENTS.md`, CI | Layers respected; test tables generated from the executed cases | Repaired: `learning/service.py` is now one module per functional group |
| Efficiency | NT-01, NT-06 | Search 25 times faster in the slowest 5 %; connections reused | The hosted app opens one connection per transaction. `MENTORA_DB_POOL=1` is prepared; measure first (`docs/deployment.md`) |

## Numbers people mix up

- PA5 is worth **130** points (25 + 100 + 5), not 140. The grading headings in the original PDF add up to 160 (30 + 110 + 20). Lam Chi Hao noticed this early and wrote a scoring note in `pa5-2026.md` on 2026-10-16. Ask the lecturer which weights count: with the second set, the reflective report is worth 20 instead of 5.
- Mentora has **9** functional groups, not 10, and 16 use cases.
