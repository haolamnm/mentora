# Quickstart: Validate the PA3 Documentation Revision

**Feature**: `001-pa3-doc-revision`
**Date**: 2026-11-06

This guide proves the revision is complete and gradeable. It validates the three deliverables without describing how to implement them. Run all commands from the repository root.

## Prerequisites

- Git working tree with the PA2 baseline available for comparison.
- `uv` installed (`command -v uv`), plus network access to `mermaid.ink` or `kroki.io`.
- The transcribed PA2 TA feedback register (inside `Changes.md` once authored).
- A PDF reader for visual verification.

## 1. Confirm the allowed change surface

This feature is documentation-only. Only the three deliverables and their PDFs may change.

```bash
git status --short
```

**Expected**: modified or new paths limited to:

```text
 M docs/management/project_plan.md
 M docs/requirements/vision_document.md
?? Changes.md
 M docs/management/project_plan.pdf
 M docs/requirements/vision_document.pdf
?? Changes.pdf
```

**Fail if**: anything under `src/`, `ui-prototype/`, `scripts/`, or another `docs/` document is modified.

## 2. Confirm version and date consistency

```bash
grep -nE '^\*\*Version:\*\*|^\*\*Date:\*\*' docs/management/project_plan.md
grep -nE '^\*\*Version:\*\*|^\*\*Date:\*\*' docs/requirements/vision_document.md
grep -nE '^\*\*Version:\*\*|^\*\*Date:\*\*' Changes.md
```

**Expected**:

```text
project_plan.md      -> Version: 1.3, Date: 2026-11-06
vision_document.md   -> Version: 1.3, Date: 2026-11-06
Changes.md           -> Version: 1.3, Date: 2026-11-06
```

## 3. Confirm change-log coverage

Every revised section must have a change row, and every feedback item must be closed.

```bash
grep -c '^| PLAN-C' Changes.md
grep -c '^| VIS-C' Changes.md
grep -c '^| TA-PLAN-' Changes.md
grep -c '^| TA-VIS-' Changes.md
```

**Expected**: each count is at least `1`. Manually confirm that the set of section identifiers in `Changes.md` matches the set of sections that differ from the PA2 baseline.

For a diff-based spot check:

```bash
git diff --stat -- docs/management/project_plan.md docs/requirements/vision_document.md
git diff -- docs/management/project_plan.md | grep -E '^\+' | head -40
```

**Fail if**: a section is visibly revised in the document but absent from `Changes.md`.

## 4. Confirm all 11 functional groups remain traceable

```bash
grep -nE '1\.5\.(1|2|3|4|5|6|7|8|9|10|11)' docs/management/project_plan.md
grep -nE '11 functional groups|11 functional-group|10 product' docs/management/project_plan.md
```

**Expected**: all 11 WBS identifiers exist, and the count is explained as 10 product groups plus 1 delivery group. No functional group name is deleted.

## 5. Confirm the Sprint 5 buffer

```bash
grep -nE '2026-12-2[5-9]|buffer|freeze|release candidate' docs/management/project_plan.md | head -20
```

**Expected**: a named feature-freeze date and at least one integration and defect-fix buffer day before the release candidate milestone.

## 6. Confirm measured velocity is stated

```bash
grep -nE 'velocity|Velocity|completed task|Jira' docs/management/project_plan.md | head -20
```

**Expected**: the Sprint 2 velocity value, its source (Jira board and Sprint Review notes), and its effect on Sprint 3-5 capacity are all present, and the same figure appears in the risk register.

## 7. Build the three PDFs

```bash
bash scripts/build_docs.sh
uv run --with reportlab python scripts/md2pdf.py Changes.md
```

Windows:

```powershell
pwsh -File scripts/build_docs.ps1
uv run --with reportlab python scripts/md2pdf.py Changes.md
```

**Expected**: both commands exit `0`; the output contains no `Mermaid rendering failed` and no `Markdown image not found`. A `mermaid.ink fallback to kroki` info line is acceptable.

## 8. Confirm the PDFs exist and are non-empty

```bash
test -s docs/management/project_plan.pdf
test -s docs/requirements/vision_document.pdf
test -s Changes.pdf
ls -lh docs/management/project_plan.pdf docs/requirements/vision_document.pdf Changes.pdf
```

**Expected**: all three files exist with non-zero size and a modification time after the final Markdown edit.

## 9. Visually inspect the PDFs

Open each PDF and check:

- The version line reads `1.3`.
- The section attribution line is visible after each graded section header.
- Tables are not clipped at the page edge.
- Every Mermaid diagram is rendered as an image, not as literal code text.
- `Changes.md` shows both document sections and the Feedback Closure Matrix.

## 10. Final gradeability checklist

- [ ] `docs/management/project_plan.md` is v1.3 and addresses every PA2 TA note.
- [ ] `docs/requirements/vision_document.md` is v1.3 and addresses every PA2 TA note.
- [ ] `Changes.md` exists at the repository root, in one file, with one section per document.
- [ ] Every change row has Section, PA2 Baseline, PA3 Revision, Rationale, Author, and Reviewer.
- [ ] Every TA note is resolved or deferred with justification.
- [ ] 5-sprint schedule, build milestones, and risk register share the same measured velocity.
- [ ] All 11 functional groups remain traceable.
- [ ] Sprint 5 has a named integration and defect-fix buffer.
- [ ] All three PDFs build with zero warnings and open correctly.
- [ ] No source code, prototype, or unrelated document was modified.

## Troubleshooting

| Symptom | Likely cause | Action |
|---------|--------------|--------|
| `Mermaid rendering failed` | Invalid diagram syntax or both renderers unreachable | Validate the diagram source; retry; record the renderer used |
| `Markdown image not found` | Broken relative image path | Restore the original path; do not move assets |
| PDF is older than Markdown | Stale build | Re-run steps 7 and 8 |
| Change-log count is lower than diff count | Missing change row | Add the missing section record |
| `git status` shows `src/` changes | Scope violation | Revert the unrelated change before submitting |
