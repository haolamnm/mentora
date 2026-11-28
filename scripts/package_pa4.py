# /// script
# requires-python = ">=3.13"
# dependencies = ["pypdf>=5"]
# ///
"""Package PA4-Group09.zip from an explicit allowlist, refusing while doccheck or the evidence audit fails.

The audit goes to dist/PA4-audit.md for the team, not into the archive the TA grades.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = "PA4-Group09"
EXCLUDED_PARTS = {
    ".git",
    "node_modules",
    ".next",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    ".cache",
    "build",
    "dist",
    ".DS_Store",
    "__MACOSX",
    ".idea",
    ".vscode",
    "Data",
}
EXCLUDED_SUFFIXES = {
    ".pyc",
    ".pyo",
    ".log",
    ".tmp",
    ".pem",
    ".key",
    ".p12",
    ".pfx",
    ".sqlite",
    ".sqlite3",
    ".db",
    ".aiff",
    ".webm",
    ".mp4",
}
SOURCE_DIRS = ["backend", "frontend", "specs", "scripts"]
DOC_DIRS = [
    "docs/requirements",
    "docs/analysis-and-design",
    "docs/test",
    "docs/pa4",
    "docs/pa4-implementation",
    "docs/assets",
]
MANAGEMENT_NAMES = ["project_plan", "ai_usage_appendix", "team_contract"]
WEEKLY = "docs/management/weekly_reports/*_PA4"
EXCLUDED_PREFIXES = {
    "docs/analysis-and-design/screenshots",
    "docs/analysis-and-design/ui_design.md",
    "docs/analysis-and-design/ui_design.pdf",
    "backend/backend",
    "frontend/screenshots",
    "frontend/README.pdf",
}
EXCLUDED_FILES = {"docs/assets/jira-pa3.png", "docs/assets/jira-sprint2.png"}
REQUIRED = [
    "README.md",
    "README.pdf",
    "Changes.md",
    "Changes.pdf",
    "docs/requirements/vision_document.md",
    "docs/requirements/vision_document.pdf",
    "docs/requirements/use_cases.md",
    "docs/requirements/use_cases.pdf",
    "docs/analysis-and-design/software_architecture_document.md",
    "docs/analysis-and-design/software_architecture_document.pdf",
    "docs/management/project_plan.md",
    "docs/management/project_plan.pdf",
    "docs/management/ai_usage_appendix.md",
    "docs/management/ai_usage_appendix.pdf",
    "docs/test/acceptance-report.md",
    "docs/test/acceptance-matrix.md",
    "backend/pyproject.toml",
    "backend/uv.lock",
    "frontend/package.json",
    "frontend/bun.lock",
    "compose.yaml",
    "scripts/dev.py",
]
PDF_DOCS = [
    "README",
    "Changes",
    "docs/requirements/vision_document",
    "docs/requirements/use_cases",
    "docs/analysis-and-design/software_architecture_document",
    "docs/management/project_plan",
    "docs/management/ai_usage_appendix",
]


def permitted(path: Path) -> bool:
    if path.is_symlink() or not path.is_file():
        return False
    rel = path.relative_to(ROOT)
    if any(part in EXCLUDED_PARTS for part in rel.parts):
        return False
    posix = rel.as_posix()
    if posix in EXCLUDED_FILES or any(posix == prefix or posix.startswith(prefix + "/") for prefix in EXCLUDED_PREFIXES):
        return False
    # Keep the archive under the portal's 20 MB cap: only screenshots a submitted document cites.
    if posix.startswith("docs/pa4-implementation/screenshots/") and not path.name.startswith(("s4-03-", "s4-04-")):
        return False
    if path.name.startswith(".env") and path.name != ".env.example":
        return False
    if path.name in {".account", ".envrc", ".netrc", "tsconfig.tsbuildinfo"}:
        return False
    return path.suffix.lower() not in EXCLUDED_SUFFIXES


def collect_files() -> list[Path]:
    result: set[Path] = set()
    for directory in SOURCE_DIRS + DOC_DIRS:
        location = ROOT / directory
        if location.exists():
            result.update(p for p in location.rglob("*") if permitted(p))
    for name in MANAGEMENT_NAMES:
        for suffix in [".md", ".pdf"]:
            path = ROOT / "docs" / "management" / (name + suffix)
            if permitted(path):
                result.add(path)
    for path in ROOT.glob(WEEKLY + ".*"):
        if path.suffix in {".md", ".pdf"} and permitted(path):
            result.add(path)
    for name in [
        ".mailmap",
        "README.md",
        "README.pdf",
        "Changes.md",
        "Changes.pdf",
        "AGENTS.md",
        "compose.yaml",
        ".gitignore",
        ".env.example",
    ]:
        path = ROOT / name
        if permitted(path):
            result.add(path)
    return sorted(result, key=lambda p: p.relative_to(ROOT).as_posix())


def evidence_gaps(files: list[Path]) -> list[str]:
    gaps = [f"Missing required file: {name}" for name in REQUIRED if not (ROOT / name).is_file()]
    if not any(ROOT.glob(WEEKLY + ".md")):
        gaps.append("PA4 weekly report missing: docs/management/weekly_reports/<date>_PA4.md (fill the .draft.md with real meetings)")
    check = subprocess.run([sys.executable, str(ROOT / "scripts/doccheck.py")], cwd=ROOT, capture_output=True, text=True)
    gaps.extend(f"doccheck: {line}" for line in check.stdout.splitlines() if line.strip())

    changes = (ROOT / "Changes.md").read_text(errors="replace") if (ROOT / "Changes.md").is_file() else ""
    if "PA3 changes" in changes[:200] and "PA4" not in changes[:400]:
        gaps.append("Changes.md still covers PA3 only; the PA4 revision and Changes section are not written")

    youtube_candidates = [
        ROOT / "docs/pa4/youtube-url.txt",
        ROOT / "docs/pa4-implementation/youtube-url.txt",
        ROOT / "deliverables/pa4-demo/youtube-url.txt",
    ]
    url = ""
    for candidate in youtube_candidates:
        if candidate.is_file():
            url = candidate.read_text().strip()
            break
    if not re.fullmatch(
        r"https://(?:www\.)?(?:youtube\.com/watch\?v=[A-Za-z0-9_-]{11}(?:&[^\s]*)?|youtu\.be/[A-Za-z0-9_-]{11}(?:\?[^\s]*)?)",
        url,
    ):
        gaps.append("Narrated demo watch URL missing or invalid (docs/pa4/youtube-url.txt)")
    if not (ROOT / "docs/assets/jira-sprint4-board.png").is_file():
        gaps.append("Current PA4 Jira screenshot missing: docs/assets/jira-sprint4-board.png")

    for name in PDF_DOCS:
        if (ROOT / f"{name}.md").is_file() and not (ROOT / f"{name}.pdf").is_file():
            gaps.append(f"Matching PDF not included yet: {name}.pdf")

    specs = [p for p in (ROOT / "specs").glob("*/spec.md")]
    if len(specs) < 8:
        gaps.append(f"Expected at least 8 Spec Kit feature specs, found {len(specs)}")
    for spec in specs:
        for suffix in ("plan.md", "tasks.md"):
            if not (spec.parent / suffix).is_file():
                gaps.append(f"Spec Kit artifact missing: {spec.parent.relative_to(ROOT).as_posix()}/{suffix}")

    for path in files:
        if path.suffix != ".md":
            continue
        for target in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", path.read_text(errors="replace")):
            target = target.split(' "', 1)[0].strip("<>")
            if re.match(r"^(https?://|data:|#)", target):
                continue
            if not (path.parent / target).exists():
                gaps.append(f"Broken image reference in {path.relative_to(ROOT)}: {target}")
    gaps.extend(brief_gaps())
    return gaps


def sections(path: Path) -> str:
    """Lower-cased heading text of a Markdown file, for presence checks."""
    if not path.is_file():
        return ""
    return "\n".join(line.lower() for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("#"))


def brief_gaps() -> list[str]:
    """Each line of docs/pa4/pa4-2026.md, the Weekly Reports and the AI Usage Guidelines that a file can prove."""
    gaps: list[str] = []
    sad = ROOT / "docs/analysis-and-design/software_architecture_document.md"
    heads = sections(sad)
    text = sad.read_text(encoding="utf-8") if sad.is_file() else ""
    for need, label in [
        ("tech stack", "B: tech stack section"),
        ("context", "B: C4 Level 1 System Context section"),
        ("container", "C: C4 Level 2 Container section"),
        ("frontend", "C: C4 Level 3 frontend component section"),
        ("backend", "C: C4 Level 3 backend component section"),
        ("deployment", "D: deployment section"),
    ]:
        if need not in heads:
            gaps.append(f"PA4 {label} missing from the architecture document")
    if text.count("```mermaid") < 5:
        gaps.append("PA4 B-D: expected at least 5 Mermaid diagrams (L1, L2, L3 frontend, L3 backend, deployment)")

    changes = sections(ROOT / "Changes.md")
    if "pa4" not in changes:
        gaps.append("PA4 A: Changes.md has no PA4 section")
    for doc in ("use-case", "architecture", "vision"):
        if doc not in changes:
            gaps.append(f"PA4 A: Changes.md has no section for the revised {doc} document")

    weekly = next(iter(sorted(ROOT.glob(WEEKLY + ".md"))), None)
    if weekly:
        heads = sections(weekly)
        if "planning" not in heads or heads.count("scrum") < 2 or "review" not in heads:
            gaps.append("PA4 F: weekly report needs Sprint Planning, two Scrum meetings and a Sprint Review (Weekly Reports.pdf)")
        body = weekly.read_text(encoding="utf-8").lower()
        for word in ("present", "absent", "went well", "went wrong", "lesson"):
            if word not in body:
                gaps.append(f"PA4 F: weekly report never records '{word}' (Weekly Reports.pdf)")

    ai = (ROOT / "docs/management/ai_usage_appendix.md").read_text(encoding="utf-8").lower()
    if "pa4" not in ai:
        gaps.append("PA4 F: AI usage appendix has no PA4 section")
    for word in ("prompt", "version", "platform"):
        if word not in ai:
            gaps.append(f"PA4 F: AI usage appendix never states the {word} (AI Usage Guidelines §5)")
    for member in ("Lam Chi Hao", "Le Nguyen Anh Tri", "Nguyen Minh Duc", "Nguyen Pham Tuan Dat", "Van Phu Duc"):
        if member.lower() not in ai:
            gaps.append(f"PA4 F: AI usage appendix has no declaration for {member} (use or the no-AI declaration)")

    tests = list((ROOT / "backend/tests").glob("test_*.py"))
    if not tests:
        gaps.append("PA4 E: Spec Kit generated tests missing")
    for spec in ("003-auth-identity", "009-connected-discovery-auth-ui"):
        tasks = ROOT / "specs" / spec / "tasks.md"
        if tasks.is_file() and "test" not in tasks.read_text(encoding="utf-8").lower():
            gaps.append(f"PA4 E: specs/{spec}/tasks.md has no test tasks")
    return gaps


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-gaps", action="store_true", help="Build a rehearsal archive even with open gaps")
    parser.add_argument("--check-only", action="store_true", help="Report files/gaps without writing an archive")
    args = parser.parse_args()

    files = collect_files()
    gaps = evidence_gaps(files)
    print(f"Allowlisted files: {len(files)}")
    for gap in gaps:
        print(f"OPEN: {gap}")
    if args.check_only or (gaps and not args.allow_gaps):
        return 2 if gaps else 0

    git_log = (
        subprocess.run(
            ["git", "-C", str(ROOT), "log", "--graph", "--date=iso-strict", "--pretty=format:%h %aN %ad %s"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        + "\n"
    )
    revision = subprocess.run(
        ["git", "-C", str(ROOT), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    audit = [
        "# PA4 package audit",
        "",
        f"Created UTC: {datetime.now(timezone.utc).isoformat()}",
        f"Git HEAD: {revision}",
        f"Allowlisted repository files: {len(files)}",
        "",
        "## Open submission gaps",
        "",
        "This archive is evidence, not a claim of course readiness. An empty list would not prove the items below are complete.",
        "",
    ]
    audit.extend(f"- {gap}" for gap in gaps) if gaps else audit.append("- None detected by the automated checks; manual review still required.")
    audit.extend(
        [
            "",
            "## Manual checks still required",
            "",
            "- Verify the narrated YouTube URL is accessible and matches this revision; URL syntax alone proves nothing.",
            "- Verify authentic planning/Scrum/review minutes, actual TA feedback, Jira screenshots and completed human review.",
            "- Confirm the architecture diagrams match the source at this revision; inconsistencies are graded.",
            "- The 20,000,000-byte cap comes from SCRUM-52 (S4-50) and the PA3 Moodle limit, not from docs/pa4/pa4-2026.md. Confirm the current portal still accepts it before upload.",
            "",
            "Dependency folders, build output, caches, real environment files, raw scraped data and unrelated deliverables are excluded.",
        ]
    )

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dist, prefix=".pa4-", suffix=".zip", delete=False) as tmp:
        temp_path = Path(tmp.name)
    try:
        with zipfile.ZipFile(temp_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for path in files:
                archive.write(path, f"{PACKAGE}/{path.relative_to(ROOT).as_posix()}")
            archive.writestr(f"{PACKAGE}/git_log.txt", git_log)
        with zipfile.ZipFile(temp_path) as archive:
            if archive.testzip() is not None:
                raise RuntimeError("Archive CRC verification failed")
            if any(not name.startswith(PACKAGE + "/") for name in archive.namelist()):
                raise RuntimeError("Unexpected archive root")
        if temp_path.stat().st_size >= 20_000_000:
            raise RuntimeError("Submission archive exceeds 20,000,000 bytes; existing archive preserved")
        destination = dist / f"{PACKAGE}.zip"
        temp_path.replace(destination)
    finally:
        if temp_path.exists():
            temp_path.unlink()

    (dist / "PA4-audit.md").write_text("\n".join(audit) + "\n", encoding="utf-8")
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    print(f"Created: {destination}")
    print(f"Size: {destination.stat().st_size / 1024 / 1024:.2f} MiB")
    print(f"SHA256: {digest}")
    print(f"Open gaps recorded in dist/PA4-audit.md: {len(gaps)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
