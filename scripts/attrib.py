# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///
"""Normalise section attribution lines to the form doccheck accepts.

    uv run scripts/attrib.py [FILE ...]          # default: every deliverable in docset
    uv run scripts/attrib.py --editor "Van Phu Duc (AI-assisted)" docs/x.md

Every report '#'/'##' section (and every Spec Kit title) gets one line:

    Performed: <human authors> | Reviewed: <rotation reviewer> | Edited: <editor>

Authors come from the section's existing line (legacy "X (source); Codex assisting Y"
forms included), or from the previous section's when a section has none. The reviewer is
proposed from the rotation in roster.toml, skipping anyone who performed or edited the
section. A proposed reviewer is only a request: the Docs check stays red until that
person approves the PR on GitHub.
"""

import argparse
import re
import sys
from pathlib import Path

import docset
from docset import Doc, Member

HEADING = re.compile(r"^(#{1,6})\s+")
LEGACY = re.compile(r"^\*?(Performed|Author|Authors):", re.I)
RETAINED = re.compile(r"^\*?Source attribution retained from the prior version:", re.I)
CANONICAL = re.compile(r"^Performed:\s*(?P<p>.+?)\s*\|\s*Reviewed:\s*(?P<r>.+?)\s*\|\s*Edited:\s*(?P<e>.+?)$")
AI = re.compile(r"\b(codex|claude|copilot|gpt|gemini|ai|agent|assistant|advisor)\b", re.I)


def find_members(text: str, members: list[Member]) -> list[Member]:
    hits: list[tuple[int, Member]] = []
    for m in members:
        for alias in sorted({m.name, *m.aliases}, key=len, reverse=True):
            if match := re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", text, re.I):
                hits.append((match.start(), m))
                break
    return [m for _, m in sorted(hits, key=lambda h: h[0])]


def authors(line: str, members: list[Member]) -> list[str]:
    """Human authors of a legacy line; a member gets '(AI-assisted)' when AI drafted for them."""
    field = re.split(r"\|\s*Reviewed:|\.\s*Reviewed:", line, maxsplit=1)[0]
    field = re.sub(r"^\*?(Performed|Authors?):\s*", "", field, flags=re.I)
    segments = [s for s in field.split(";") if s.strip()]
    sourced = [s for s in segments if "(source)" in s] or segments
    found: list[str] = []
    for segment in sourced:
        for m in find_members(segment, members):
            label = f"{m.name} (AI-assisted)" if AI.search(segment) else m.name
            if all(not f.startswith(m.name) for f in found):
                found.append(label)
    if not found:
        for m in find_members(field, members):
            found.append(f"{m.name} (AI-assisted)")
    return found


def reviewer(performed: list[str], editor: str, members: list[Member]) -> str:
    by_github = {m.github: m for m in members}
    taken = {m.id for p in (*performed, editor) for m in find_members(p, members)}
    first = find_members(performed[0], members)[0]
    candidate = by_github[first.reviewer]
    for _ in members:
        if candidate.id not in taken:
            return candidate.name
        candidate = by_github[candidate.reviewer]
    # The rotation is two cycles (Hao→Dat→P. Duc→Hao, Tri↔M. Duc); fall back to anyone independent.
    free = [m for m in members if m.id not in taken]
    if not free:
        raise ValueError(f"no reviewer outside {performed} and {editor}")
    return free[0].name


def valid(line: str, members: list[Member]) -> bool:
    """An already-canonical line naming only humans, with an independent reviewer, is kept as written."""
    match = CANONICAL.match(line)
    if not match:
        return False
    bare = {k: re.sub(r"\([^)]*\)", "", v) for k, v in match.groupdict().items()}
    if any(AI.search(v) for v in bare.values()):
        return False
    people = {k: find_members(v, members) for k, v in bare.items()}
    if not all(people.values()):
        return False
    authors_ = {m.id for m in (*people["p"], *people["e"])}
    return all(m.id not in authors_ for m in people["r"])


def rewrite(doc: Doc, editor: str, members: list[Member]) -> bool:
    lines = doc.path.read_text(encoding="utf-8").split("\n")
    out: list[str] = []
    inherited: list[str] = []
    fenced = False
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if RETAINED.match(line.strip()) and not fenced:
            i += 1
            if out and not out[-1].strip() and i < len(lines) and not lines[i].strip():
                i += 1
            continue
        out.append(line)
        heading = HEADING.match(line)
        i += 1
        if fenced or not heading:
            continue
        level = len(heading.group(1))
        if level > 2 or (doc.kind == "spec" and level > 1):
            continue
        j = i
        while j < len(lines) and not lines[j].strip():
            j += 1
        current = lines[j].strip() if j < len(lines) else ""
        if valid(current, members):
            inherited = authors(current, members)
            continue
        found = authors(current, members) if LEGACY.match(current) else []
        if LEGACY.match(current):
            i = j + 1
        performed = found or inherited or ["Lam Chi Hao (AI-assisted)"]
        inherited = performed
        out.append(f"Performed: {', '.join(performed)} | Reviewed: {reviewer(performed, editor, members)} | Edited: {editor}")
        if i < len(lines) and lines[i].strip():
            out.append("")
    text = "\n".join(out)
    if text != doc.path.read_text(encoding="utf-8"):
        doc.path.write_text(text, encoding="utf-8")
        return True
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--editor", default="Lam Chi Hao (AI-assisted)")
    args = parser.parse_args()
    members = docset.roster()
    targets = docset.docs()
    if args.files:
        wanted = {f.resolve() for f in args.files}
        targets = [d for d in targets if d.path in wanted]
    changed = [d.rel for d in targets if rewrite(d, args.editor, members)]
    print("\n".join(changed) or "no changes", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
