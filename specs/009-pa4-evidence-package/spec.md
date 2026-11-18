# Feature specification: PA4 evidence package
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Created 2026-11-18. Task: S4-50 / SCRUM-102. Planning source: `docs/management/sprint4/plan.json`. Brief: `docs/pa4/pa4-2026.md`.

## Purpose
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

Produce a reproducible `PA4-Group09.zip` from an explicit allowlist of real repository artifacts, and record every missing course item so the package never implies submission readiness it does not have.

## Stories and acceptance
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- A single script builds `dist/PA4-Group09.zip` with the required root folder and no dependency, build, cache, secret or raw-data files.
- Documents, architecture, Spec Kit artifacts, tests and source are included from their current paths, not obsolete PA3 paths.
- Missing items are reported as open gaps in `PACKAGE-AUDIT.md`: the current `Changes.md` scope, the narrated demo URL, the PA4 Jira screenshot, and any Spec Kit artifact that does not exist.
- The archive passes CRC verification, keeps the required root prefix, stays below the 20 MB limit and can be opened after creation.
- Git log and the exact revision are exported into the archive; no meeting, TA feedback or provider result is invented.

## Non-goals
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- Writing another owner's missing Spec Kit artifacts or demo narration.
- Claiming submission readiness when the audit lists open items.
- Changing application code or historical course records.

## Constraints
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- Never include `.env`, keys, `node_modules`, `.venv`, `.next`, caches or the raw scraped `Data/` directory.
- Do not edit merged migrations or rewrite dated evidence.
- A human teammate must review the archive and the open gaps before submission.
