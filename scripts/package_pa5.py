# /// script
# requires-python = ">=3.13"
# dependencies = ["pypdf>=5"]
# ///
"""Build PA5-Group09.zip: every document in its final version, the source, specs and tests.

Only files tracked by Git are packed, so local secrets and drafts cannot slip in. Missing
work is listed and stops the build; --allow-gaps builds a rehearsal archive anyway.

    uv run scripts/package_pa5.py --check-only
    uv run scripts/package_pa5.py
"""

import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import docset

ROOT = docset.ROOT
PACKAGE = "PA5-Group09"
# Limit of the PA3 Moodle upload; the PA5 portal may differ.
MAX_BYTES = 20_000_000
INCLUDE = (
    "backend/", "frontend/", "specs/", "scripts/", ".specify/",
    "docs/requirements/", "docs/analysis-and-design/", "docs/test/", "docs/pa4-implementation/", "docs/assets/",
    "docs/management/", "docs/deployment", "docs/pa5/demo-script",
    "README.", "Changes.", "AGENTS.md", "compose.yaml", ".mailmap", ".gitignore", ".env.example", ".python-version",
)  # fmt: skip
EXCLUDE = ("docs/management/sprint4/", "docs/management/master-plan/", "docs/management/MASTER_PLAN", "frontend/screenshots/")
IMAGES = {".png", ".jpg", ".jpeg", ".svg", ".webp"}
REQUIRED = {
    "docs/management/reflective_report.md": "each member writes their own reflection (docs/pa5/reflection-notes.md has facts and questions)",
    "docs/management/weekly_reports/*_PA5.md": "Sprint 5 minutes: planning, two Scrum meetings, review",
    "docs/management/ai_usage_appendix.md": "AI usage report",
    "docs/test/test_plan.md": "test plan",
    "docs/test/test_cases.md": "test cases",
    "docs/test/test_reports.md": "execution results and bug reports",
}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def collect() -> list[str]:
    tracked = [f for f in git("ls-files", "-z").split("\0") if f.startswith(INCLUDE) and not f.startswith(EXCLUDE)]
    # A document image is packed only when a packed document shows it.
    cited = {
        ((ROOT / f).parent / target).resolve()
        for f in tracked
        if f.endswith(".md")
        for target in re.findall(r"!\[[^\]]*\]\(([^)\s]+)", (ROOT / f).read_text("utf-8", errors="replace"))
    }
    return [f for f in tracked if not (f.startswith("docs/") and Path(f).suffix in IMAGES) or (ROOT / f).resolve() in cited]


def gaps() -> list[str]:
    found = [f"{pattern}: {why}" for pattern, why in REQUIRED.items() if not any(ROOT.glob(pattern))]
    appendix = (ROOT / "docs/management/ai_usage_appendix.md").read_text("utf-8")
    pa5 = appendix.partition("## PA5")[2]
    found += [
        f"docs/management/ai_usage_appendix.md: no PA5 declaration by {m.name} (use, or none)"
        for m in docset.roster()
        if m.name not in re.sub(r"^Performed:.*$", "", pa5, flags=re.M)
    ]
    if git("status", "--porcelain", "--untracked-files=no").strip():
        found.append("Tracked files have uncommitted changes; the archive would not match a commit")
    check = subprocess.run([sys.executable, "scripts/doccheck.py"], cwd=ROOT, capture_output=True, text=True)
    if check.returncode:
        found += [f"doccheck: {line}" for line in (check.stdout + check.stderr).splitlines() if line.strip()]
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--allow-gaps", action="store_true", help="build a rehearsal archive although work is missing")
    parser.add_argument("--check-only", action="store_true", help="list the gaps, build nothing")
    args = parser.parse_args()

    missing = gaps()
    for gap in missing:
        print(f"OPEN: {gap}")
    if args.check_only or (missing and not args.allow_gaps):
        return 2 if missing else 0

    target = ROOT / "dist" / f"{PACKAGE}{'-rehearsal' if missing else ''}.zip"
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in collect():
            if (ROOT / name).is_file():
                archive.write(ROOT / name, f"{PACKAGE}/{name}")
        log = git("log", "--graph", "--date=iso-strict", "--pretty=format:%h %aN %ad %s")
        archive.writestr(f"{PACKAGE}/git_log.txt", log + "\n")
    size = target.stat().st_size
    print(f"{target.relative_to(ROOT)}: {size / 1e6:.1f} MB")
    if size >= MAX_BYTES:
        print(f"OPEN: larger than {MAX_BYTES / 1e6:.0f} MB")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
