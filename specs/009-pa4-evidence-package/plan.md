# Plan: PA4 evidence package
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

## Approach
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

1. Reuse the audited allowlist pattern from `scripts/package_pa3.py`, updated to the current `backend/`, `frontend/`, `specs/` and `docs/` layout.
2. Keep a curated `REQUIRED` list for the PA4 brief sections A–F and a `PDF_DOCS` list for Markdown/PDF pairs.
3. Detect evidence gaps instead of failing silently: PA4 `Changes.md`, the narrated demo URL, the current Jira screenshot, per-spec `plan.md`/`tasks.md`, broken local image links.
4. Write `PACKAGE-AUDIT.md` into the archive with the revision, gap list and manual checks.
5. Verify the archive with `zipfile.testzip()`, the root prefix and the size limit before replacing `dist/PA4-Group09.zip`.

## Layout
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- `backend/`, `frontend/`, `specs/`, `scripts/` — implementation and Spec Kit artifacts.
- `docs/requirements`, `docs/analysis-and-design`, `docs/test`, `docs/management`, `docs/pa4`, `docs/pa4-implementation`, `docs/assets`, `deliverables` — documents and evidence.
- Root `README`, `Changes`, `AGENTS.md`, `compose.yaml`, `.env.example`.

## Verification
Performed: AI agent assisting Van Phu Duc. Reviewed: human peer review pending. Edited: AI agent.

- `python3 scripts/package_pa4.py --check-only` prints the allowlisted count and every open gap.
- `python3 scripts/package_pa4.py` builds the archive and prints path, size and SHA-256.
- Open the archive with `unzip -l` and confirm the `PA4-Group09/` prefix and that no excluded folder appears.
