# Audit against the course topics

Done by Lam Chi Hao with Claude Code on 2026-12-24. For each topic: what the course expects, where Mentora shows it, and what is still weak. Working file, not part of the package.

| Topic | Where to look | State | Still weak |
| --- | --- | --- | --- |
| Software ethics | Vision §6.4 | Added in PA5 | A policy for minors is needed before a real pilot |
| Process model | Plan §1.3 | Added: comparison and choice of Scrum | — |
| Agile and Scrum | Plan §1.3, §5; weekly reports; Jira | Sprint 5 entered in Jira late and labelled | Minutes of the December meetings; the retrospective is still to be held |
| Requirements | Vision; use cases §3.5 (25 user stories) | Complete for 9 groups and 16 use cases | — |
| Non-functional requirements | Vision §6 | Measured for the first time in PA5 | Hosted performance (NFR-05), backup restore (NFR-08) |
| Use-case model | Use cases §3.1, §3.4 | One diagram per functional group; include and extend explained | — |
| System models | Use case (use cases §3), context and components (C4), data (architecture §11), state (test plan §3.4), activity (user flows §2), sequence (architecture §8.3) | Complete | — |
| Architecture patterns | Architecture §8.1 | Added: client–server and repository, layered inside; why not MVC or pipe and filter | — |
| Design patterns | Architecture §8.2 | Matches the code | — |
| UI and UX | `ui_design.md`; NT-08, NT-09 | One new defect found and fixed (BUG-15) | No test with people outside the team |
| Specifications (Spec Kit) | 15 folders in `specs/` | User stories, requirements, edge cases, data and executed scenarios added to the thin ones | Several were completed after the code, and they say so |
| Development testing | Test plan §3.1 | Unit, component, integration and property tests; in CI | — |
| Release testing | Test report §2 and §3 | System, performance, load, stress, endurance, recovery, browsers, accessibility | Real Gemini answers were checked with two sets of notes only |
| User testing | Test plan §9 | Protocol only | Alpha, beta and acceptance need people |
| Project management | Plan §2, §3.3, §3.4, §7 | Staffing, Gantt chart, milestones, risks with monitoring | — |
| Reproducibility | README, `compose.yaml`, lock files, pinned CI | One command starts the product; one command repeats the tests | — |
| Maintainability | One package per group, `AGENTS.md`, CI | Layers respected; test tables generated from the executed cases | `learning/service.py` serves four groups and could be split |
| Efficiency | NT-01, NT-06 | Search 25 times faster in the slowest 5 %; connections reused | The hosted app opens one connection per transaction |

## Numbers people mix up

- PA5 is worth **130** points (25 + 100 + 5), not 140. The grading headings in the brief add up to 160, which the brief itself does not explain.
- Mentora has **9** functional groups, not 10, and 16 use cases.
