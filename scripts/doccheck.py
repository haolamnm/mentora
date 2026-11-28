# /// script
# requires-python = ">=3.13"
# dependencies = ["pypdf>=5"]
# ///
"""Reject the submission defects the lecturer has marked down before.

    uv run scripts/doccheck.py            # every check
    uv run scripts/doccheck.py --pr 123   # also: every reviewer it names approved PR 123

Each check maps to past feedback: PDFs with raw Markdown or missing pages, stale PDFs,
broken images, sections without a human performer/reviewer/editor, "not provided"
placeholders, commit authors nobody can map to a student, incomplete Spec Kit sets,
and banner comments in code.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path

import docset
from docset import ROOT, Doc, Member, member_for
from pypdf import PdfReader

AI_WORDS = re.compile(r"\b(codex|claude|copilot|chatgpt|gpt|gemini|cursor|ai|agent|assistant|advisor|bot)\b", re.I)
PLACEHOLDERS = re.compile(
    r"not provided|review pending|approval pending|pending (team |human |peer )?(review|approval)"
    r"|\bTBD\b|\bTODO\b|to be (filled|confirmed|added)|lorem ipsum|<!--\s*fill",
    re.I,
)
ATTRIBUTION = re.compile(
    r"^\*?Performed:\s*(?P<performed>.+?)\s*\|\s*Reviewed:\s*(?P<reviewed>.+?)\s*\|\s*Edited:\s*(?P<edited>.+?)\*?\s*$"
)
DIVIDER = re.compile(r"^\s*(#|//|--|/\*|\*|;)\s*([-=*#~_]{4,}|[-=*#~_]{2,}\s.+\s[-=*#~_]{2,})")
CODE_SUFFIXES = {".py", ".ts", ".tsx", ".js", ".mjs", ".sql", ".css", ".sh", ".ps1", ".yml", ".yaml", ".toml"}
RAW_MARKDOWN = re.compile(r"^\s*#{1,6}\s|\*\*\S|```|^\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)[^)]*\)|<img[^>]+src=\"([^\"]+)\"")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*$")
SPEC_FILES = ("spec.md", "plan.md", "tasks.md")
VENDORED = (".specify/", ".agents/")


@dataclass(frozen=True, slots=True)
class Finding:
    check: str
    where: str
    what: str

    def __str__(self) -> str:
        return f"[{self.check}] {self.where}: {self.what}"


@dataclass(frozen=True, slots=True)
class Attribution:
    line: int
    performed: tuple[str, ...]
    reviewed: tuple[str, ...]
    edited: tuple[str, ...]


def names(field: str) -> tuple[str, ...]:
    """Split 'A, B and C (AI-assisted)' into names; parenthetical notes are allowed and ignored."""
    plain = re.sub(r"\([^)]*\)", "", field)
    return tuple(n.strip() for n in re.split(r",|;|\band\b|&", plain) if n.strip())


def plain(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[*`]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def words(text: str) -> str:
    """Letters and digits only, so fonts that drop emoji or reflow punctuation still compare equal."""
    return " ".join(re.findall(r"[^\W_]+", text.casefold()))


def lines_outside_code(path: Path) -> Iterator[tuple[int, str]]:
    fenced = False
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            yield number, line


def attributions(doc: Doc) -> Iterator[Finding | Attribution]:
    """Yield each section's attribution, or a finding where a section has none.

    Reports need one under every '#'/'##' heading; Spec Kit files need one under the title.
    """
    lines = list(lines_outside_code(doc.path))
    for i, (number, line) in enumerate(lines):
        heading = HEADING.match(line)
        if not heading:
            continue
        level = len(heading.group(1))
        if level > 2 or (doc.kind == "spec" and level > 1):
            continue
        following = next((ln for ln in lines[i + 1 :] if ln[1].strip()), None)
        match = ATTRIBUTION.match(following[1].strip()) if following else None
        if following is None or match is None:
            yield Finding(
                "attribution",
                f"{doc.rel}:{number}",
                f"'{plain(heading.group(2))}' lacks 'Performed: … | Reviewed: … | Edited: …' on its first line",
            )
            continue
        yield Attribution(following[0], names(match["performed"]), names(match["reviewed"]), names(match["edited"]))


def check_attribution(members: list[Member]) -> Iterator[Finding]:
    for doc in docset.docs():
        for item in attributions(doc):
            if isinstance(item, Finding):
                yield item
                continue
            where = f"{doc.rel}:{item.line}"
            for role, people in (("Performed", item.performed), ("Reviewed", item.reviewed), ("Edited", item.edited)):
                if not people:
                    yield Finding("attribution", where, f"{role} is empty")
                for person in people:
                    if AI_WORDS.search(person) or member_for(person, members) is None:
                        yield Finding(
                            "attribution",
                            where,
                            f"{role} '{person}' is not a team member in roster.toml (AI help goes in parentheses)",
                        )
            authors = {m.id for p in (*item.performed, *item.edited) if (m := member_for(p, members))}
            for person in item.reviewed:
                reviewer = member_for(person, members)
                if reviewer and reviewer.id in authors:
                    yield Finding("attribution", where, f"'{person}' reviewed work they performed or edited")


def check_placeholders() -> Iterator[Finding]:
    for doc in docset.docs():
        for number, line in lines_outside_code(doc.path):
            if hit := PLACEHOLDERS.search(line):
                yield Finding("placeholder", f"{doc.rel}:{number}", f"'{hit.group(0)}': record the real fact or remove the line")


def check_images() -> Iterator[Finding]:
    for doc in docset.docs():
        for number, line in lines_outside_code(doc.path):
            for match in IMAGE.finditer(line):
                target = match.group(1) or match.group(2)
                if re.match(r"https?://", target):
                    yield Finding(
                        "image", f"{doc.rel}:{number}", f"remote image {target} will not render offline; commit the file"
                    )
                elif not (doc.path.parent / target).resolve().is_file():
                    yield Finding("image", f"{doc.rel}:{number}", f"missing image {target}")


def check_pdfs() -> Iterator[Finding]:
    for doc in docset.docs():
        if not doc.pdf.is_file():
            yield Finding("pdf", doc.rel, "no PDF; run `uv run --with reportlab python scripts/md2pdf.py`")
            continue
        digest = "sha256:" + hashlib.sha256(doc.path.read_bytes()).hexdigest()
        reader = PdfReader(doc.pdf)
        subject = (reader.metadata or {}).get("/Subject")
        if subject != digest:
            yield Finding(
                "pdf", doc.pdf.relative_to(ROOT).as_posix(), "stale: built from a different Markdown version; rebuild it"
            )
            continue
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        flat = words(text)
        for number, line in enumerate(text.splitlines(), 1):
            if RAW_MARKDOWN.search(line):
                yield Finding(
                    "pdf",
                    doc.pdf.relative_to(ROOT).as_posix(),
                    f"raw Markdown in rendered text line {number}: {line.strip()[:60]}",
                )
                break
        for number, line in lines_outside_code(doc.path):
            if (heading := HEADING.match(line)) and words(plain(heading.group(2)))[:40] not in flat:
                yield Finding(
                    "pdf",
                    doc.pdf.relative_to(ROOT).as_posix(),
                    f"section '{plain(heading.group(2))}' (md line {number}) missing from the PDF",
                )


def check_authors(members: list[Member]) -> Iterator[Finding]:
    known = {f"{m.name} ({m.id})" for m in members}
    out = subprocess.run(["git", "log", "--format=%aN <%aE>"], cwd=ROOT, capture_output=True, text=True, check=True)
    for author in sorted(set(out.stdout.splitlines())):
        name = author.rsplit(" <", 1)[0]
        if name not in known and not name.endswith("[bot]"):
            yield Finding("authors", ".mailmap", f"commit author '{author}' does not map to a student; add it to .mailmap")


def check_specs() -> Iterator[Finding]:
    seen: dict[str, str] = {}
    for folder in sorted(p for p in (ROOT / "specs").iterdir() if p.is_dir()):
        number = folder.name.split("-", 1)[0]
        if number in seen:
            yield Finding("speckit", f"specs/{folder.name}", f"number {number} already used by specs/{seen[number]}")
        seen.setdefault(number, folder.name)
        for name in SPEC_FILES:
            if not (folder / name).is_file():
                yield Finding("speckit", f"specs/{folder.name}", f"missing {name}")
    if not (ROOT / "specs/constitution.md").is_file():
        yield Finding("speckit", "specs", "missing constitution.md")


def check_dividers() -> Iterator[Finding]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    for rel in out.stdout.splitlines():
        path = ROOT / rel
        if path.suffix not in CODE_SUFFIXES or not path.is_file() or rel.startswith(VENDORED):
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if DIVIDER.match(line):
                yield Finding("divider", f"{rel}:{number}", "banner/divider comment; let the code structure speak")


def check_pr(number: int, members: list[Member]) -> Iterator[Finding]:
    """Every reviewer named on a changed attribution line must have approved this PR."""
    reviews = json.loads(
        subprocess.run(
            ["gh", "api", f"repos/{{owner}}/{{repo}}/pulls/{number}/reviews", "--paginate"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )
    latest: dict[str, str] = {}
    for review in reviews:
        latest[review["user"]["login"].casefold()] = review["state"]
    approved = {login for login, state in latest.items() if state == "APPROVED"}
    diff = subprocess.run(["gh", "pr", "diff", str(number)], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    current = ""
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("+") and not line.startswith("+++") and (match := ATTRIBUTION.match(line[1:].strip())):
            for person in names(match["reviewed"]):
                reviewer = member_for(person, members)
                if reviewer and reviewer.github.casefold() not in approved:
                    yield Finding(
                        "review",
                        current,
                        f"names {reviewer.name} as reviewer, but @{reviewer.github} has not approved PR #{number}",
                    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pr", type=int, help="also require GitHub approval from every reviewer this PR names")
    parser.add_argument("--skip", action="append", default=[], help="skip a check by name (local use only)")
    args = parser.parse_args()
    members = docset.roster()
    checks: dict[str, Callable[[], Iterator[Finding]]] = {
        "attribution": lambda: check_attribution(members),
        "placeholder": check_placeholders,
        "image": check_images,
        "pdf": check_pdfs,
        "authors": lambda: check_authors(members),
        "speckit": check_specs,
        "divider": check_dividers,
    }
    if args.pr:
        checks["review"] = lambda: check_pr(args.pr, members)
    findings = [f for name, run in checks.items() if name not in args.skip for f in run()]
    for finding in findings:
        print(finding)
    counts = {name: sum(f.check == name for f in findings) for name in checks if name not in args.skip}
    print("doccheck:", ", ".join(f"{name} {n}" for name, n in counts.items()), file=sys.stderr)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
