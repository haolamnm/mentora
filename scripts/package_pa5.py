# /// script
# requires-python = ">=3.13"
# dependencies = ["pypdf>=7", "pillow>=11"]
# ///
"""Build PA5-Group09.zip: every document in its final version, the source, specs and tests.

Files are read from the last commit, so local edits, secrets and drafts cannot slip in. Screenshots
and images in large PDFs are recompressed in the archive; the repository keeps the originals. Missing
work is listed and stops the build; --allow-gaps builds a rehearsal archive anyway.

    uv run scripts/package_pa5.py --check-only
    uv run scripts/package_pa5.py
"""

import argparse
import io
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import docset
from PIL import Image
from pypdf import PdfReader, PdfWriter

ROOT = docset.ROOT
PACKAGE = "PA5-Group09"
# Limit of the PA3 Moodle upload; the PA5 portal may differ.
MAX_BYTES = 20_000_000
INCLUDE = (
    "backend/", "frontend/", "specs/", "scripts/", ".specify/",
    "docs/requirements/", "docs/analysis-and-design/", "docs/test/", "docs/pa4-implementation/", "docs/assets/",
    "docs/management/", "docs/deployment", "docs/pa5/demo-script",
    "README.", "Changes.", "AGENTS.md", "compose.yaml", "vercel.json", ".mailmap", ".gitignore", ".env.example", ".python-version",
)  # fmt: skip
EXCLUDE = ("docs/management/sprint4/", "docs/management/master-plan/", "docs/management/MASTER_PLAN", "frontend/screenshots/", "frontend/README.pdf")
IMAGES = {".png", ".jpg", ".jpeg", ".svg", ".webp"}
REQUIRED = {
    "docs/management/reflective_report.md": "each member writes their own reflection (docs/pa5/reflective-report-draft.md has facts and questions)",
    "docs/management/weekly_reports/*_PA5.md": "Sprint 5 minutes: planning, two Scrum meetings, review",
    "docs/management/ai_usage_appendix.md": "AI usage report",
    "docs/test/test_plan.md": "test plan",
    "docs/test/test_cases.md": "test cases",
    "docs/test/test_reports.md": "execution results and bug reports",
}


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def content(name: str) -> bytes:
    return subprocess.run(["git", "show", f"HEAD:{name}"], cwd=ROOT, check=True, capture_output=True).stdout


def on_white(image: Image.Image) -> Image.Image:
    """Flatten transparency; a plain RGB conversion would turn it black."""
    layer = image.convert("RGBA")
    page = Image.new("RGBA", layer.size, "white")
    return Image.alpha_composite(page, layer).convert("RGB")


def shrink_pdf(data: bytes) -> bytes:
    """Store the screenshots of a PDF as JPEG; text and page count stay the same."""
    writer = PdfWriter(clone_from=PdfReader(io.BytesIO(data)))
    for page in writer.pages:
        for image in page.images:
            if image.image and len(image.data) > 15_000:
                picture = on_white(image.image)
                picture.thumbnail((1200, 2000))
                image.replace(picture, quality=70)
    writer.compress_identical_objects(remove_unreferenced=True)
    result = io.BytesIO()
    writer.write(result)
    return min(data, result.getvalue(), key=len)


def shrink_png(data: bytes) -> bytes:
    """Reduce a screenshot to 256 colours at the same size."""
    result = io.BytesIO()
    on_white(Image.open(io.BytesIO(data))).quantize(256).save(result, "PNG", optimize=True)
    return min(data, result.getvalue(), key=len)


def collect() -> list[str]:
    tracked = [f for f in git("ls-tree", "-r", "-z", "--name-only", "HEAD").split("\0") if f.startswith(INCLUDE) and not f.startswith(EXCLUDE)]
    # A document image is packed only when a packed document shows it.
    cited = {
        ((ROOT / f).parent / target).resolve()
        for f in tracked
        if f.endswith(".md")
        for target in re.findall(r"!\[[^\]]*\]\(([^)\s]+)", content(f).decode("utf-8", errors="replace"))
    }
    return [f for f in tracked if not (f.startswith("docs/") and Path(f).suffix in IMAGES) or (ROOT / f).resolve() in cited]


def gaps() -> list[str]:
    found = [f"{pattern}: {why}" for pattern, why in REQUIRED.items() if not any(ROOT.glob(pattern))]
    for report in ROOT.glob("docs/management/weekly_reports/*_PA5.md"):
        if "## Sprint 5 Review" not in report.read_text("utf-8"):
            found.append(f"{report.relative_to(ROOT)}: no Sprint 5 Review and retrospective yet")
    appendix = (ROOT / "docs/management/ai_usage_appendix.md").read_text("utf-8")
    pa5 = appendix.partition("## PA5")[2]
    found += [
        f"docs/management/ai_usage_appendix.md: no PA5 declaration by {m.name} (use, or none)"
        for m in docset.roster()
        if m.name not in re.sub(r"^Performed:.*$", "", pa5, flags=re.M)
    ]
    check = subprocess.run([sys.executable, "scripts/doccheck.py"], cwd=ROOT, capture_output=True, text=True)
    if check.returncode:
        found += [f"doccheck: {line}" for line in (check.stdout + check.stderr).splitlines() if line.strip()]
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--allow-gaps", action="store_true", help="build a rehearsal archive although work is missing")
    parser.add_argument("--check-only", action="store_true", help="list the gaps, build nothing")
    args = parser.parse_args()

    if git("status", "--porcelain", "--untracked-files=no").strip():
        print("NOTE: uncommitted changes are not packed")
    missing = gaps()
    for gap in missing:
        print(f"OPEN: {gap}")
    if args.check_only or (missing and not args.allow_gaps):
        return 2 if missing else 0

    target = ROOT / "dist" / f"{PACKAGE}{'-rehearsal' if missing else ''}.zip"
    target.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in collect():
            data = content(name)
            if name.endswith(".pdf") and len(data) > 130_000:
                data = shrink_pdf(data)
            elif name.endswith(".png") and name.startswith("docs/"):
                data = shrink_png(data)
            archive.writestr(f"{PACKAGE}/{name}", data)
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
