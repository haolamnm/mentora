# Contract: Clean PDF and Mermaid Build

**Feature**: `001-pa3-doc-revision`
**Consumers**: Build operator, PA3 grader verifying the PDF set

## Build inputs

| Deliverable | Source path | PDF path |
|-------------|-------------|----------|
| Project plan | `docs/management/project_plan.md` | `docs/management/project_plan.pdf` |
| Vision document | `docs/requirements/vision_document.md` | `docs/requirements/vision_document.pdf` |
| Changes log | `Changes.md` | `Changes.pdf` |

## Commands

Full documentation build (auto-discovers all Markdown under `docs/`):

```bash
bash scripts/build_docs.sh
```

Explicit build (required for the root-level change log, optional for the targets):

```bash
uv run --with reportlab python scripts/md2pdf.py Changes.md
uv run --with reportlab python scripts/md2pdf.py docs/management/project_plan.md
uv run --with reportlab python scripts/md2pdf.py docs/requirements/vision_document.md
```

Windows equivalents use `pwsh -File scripts/build_docs.ps1` and the same explicit `uv` invocations.

## Zero-warning definition

A build is clean when all of the following hold:

1. The command exits with status `0`.
2. No line contains `Mermaid rendering failed`.
3. No line contains `Markdown image not found`.
4. No Mermaid fenced block is skipped or replaced by alt text.
5. Every expected PDF file exists and is non-zero bytes.
6. Every expected PDF opens and shows its diagrams and tables.

The converter deliberately aborts on a Mermaid failure. Therefore a non-zero exit or the string `Mermaid rendering failed` is a release blocker, not a warning to ignore.

## Network and fallback policy

- The primary renderer is `mermaid.ink`; the built-in fallback is `kroki.io`.
- A fallback message such as `[info] mermaid.ink fallback to kroki` is acceptable and must be recorded in the build note.
- If both renderers are unreachable, the build is not clean; retry at a later time or use a local Mermaid CLI, and record the substitute renderer.

## Acceptance test

```bash
set -e
bash scripts/build_docs.sh
uv run --with reportlab python scripts/md2pdf.py Changes.md
test -s docs/management/project_plan.pdf
test -s docs/requirements/vision_document.pdf
test -s Changes.pdf
```

Then open each PDF and confirm that the version line reads `1.3`, that every section attribution is visible, and that every Mermaid diagram appears as an image.

## Non-goals

- The build contract does not permit editing `scripts/md2pdf.py` to change styling.
- The build contract does not require a new toolchain, a Node installation, or a browser-based renderer.
