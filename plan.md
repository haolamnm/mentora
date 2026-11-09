# PA3 Documentation-Only Implementation Plan

## Scope

This PA3 pass is limited to documentation and one packaging script on branch
`001-pa3-doc-revision`. It must not modify `ui-prototype/`, frontend source,
Python/backend source, tests, or any other application code.

## Files in scope

- `docs/management/weekly_reports.md`: add Sprint 3 Planning, two Scrum meeting
  records, and Sprint Review & Retrospective. Use only verified evidence and
  keep explicit TODOs for evidence that has not been captured.
- `docs/management/ai_usage_appendix.md`: add the truthful Sprint 3 interaction
  log and update the declaration/version. Do not backfill prompts or output.
- `docs/requirements/use_cases.md`: add a `Prototype Screens` block after each
  UC specification. Each block identifies the screenshot location and remains
  a TODO until a human captures the existing prototype screen.
- `scripts/package_pa3.sh`: create `dist/PA3-Group09.zip`, export `git_log.txt`,
  exclude `.git` and generated/dependency directories, enforce required files,
  verify the archive, and hard-fail at 20 MiB or larger.

## Screenshot TODO map

The TODO blocks in `docs/requirements/use_cases.md` reserve these paths:

`docs/requirements/screenshots/UC-01.jpg` through
`docs/requirements/screenshots/UC-11.jpg`.

Screenshots must be captured from the existing frontend by a human. No frontend
route, component, stylesheet, or asset is changed by this plan.

## Evidence constraints

- Do not fabricate Jira screenshots, meeting attendance, defect metrics, test
  results, demo links, peer sign-off, or AI prompts.
- The package omits `.git` because the archive has a strict 20 MiB limit; the
  complete history is exported as `git_log.txt` instead.
- `Changes.pdf` and `docs/assets/jira-sprint3.png` remain required package
  artifacts and must be supplied by the team before final packaging.

## Verification

1. Check the changed-file allowlist and confirm no frontend/backend/Python file
   changed.
2. Run `bash -n scripts/package_pa3.sh`.
3. Run the package script after all required human artifacts exist.
4. Verify the resulting archive is strictly smaller than `20,971,520` bytes,
   passes `unzip -t`, and contains none of `.git`, `node_modules`, `.next`,
   `venv`, `.venv`, `__pycache__`, or `dist`.
