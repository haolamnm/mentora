"""The current course deliverables and the team roster, shared by md2pdf, doccheck and packaging.

Historical records (docs/pa1-3, pa3-submission, past weekly reports, sprint logs) are
deliberately outside the set: they are dated evidence and are never rebuilt or rewritten.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import tomllib

ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "docs/management/roster.toml"

Kind = Literal["report", "spec"]

REPORTS = (
    "README.md",
    "Changes.md",
    "docs/requirements/*.md",
    "docs/analysis-and-design/*.md",
    "docs/management/project_plan.md",
    "docs/management/ai_usage_appendix.md",
    "docs/management/team_contract.md",
    "docs/management/weekly_reports/*_PA[4-9].md",
    "docs/pa4-implementation/*.md",
    "docs/test/*.md",
)
SPECS = ("specs/*/spec.md", "specs/*/plan.md", "specs/*/tasks.md")


@dataclass(frozen=True, slots=True)
class Doc:
    path: Path
    kind: Kind

    @property
    def rel(self) -> str:
        return self.path.relative_to(ROOT).as_posix()

    @property
    def pdf(self) -> Path:
        return self.path.with_suffix(".pdf")


@dataclass(frozen=True, slots=True)
class Member:
    id: str
    name: str
    github: str
    reviewer: str
    aliases: tuple[str, ...]
    emails: tuple[str, ...]


def docs() -> list[Doc]:
    found: dict[Path, Doc] = {}
    for kind, patterns in (("report", REPORTS), ("spec", SPECS)):
        for pattern in patterns:
            for path in sorted(ROOT.glob(pattern)):
                found.setdefault(path, Doc(path, kind))
    return sorted(found.values(), key=lambda d: d.rel)


def roster() -> list[Member]:
    data = tomllib.loads(ROSTER.read_text(encoding="utf-8"))
    return [
        Member(m["id"], m["name"], m["github"], m["reviewer"], tuple(m["aliases"]), tuple(m["emails"])) for m in data["member"]
    ]


def norm(name: str) -> str:
    return re.sub(r"\s+", " ", name).strip().casefold()


def member_for(name: str, members: list[Member]) -> Member | None:
    key = norm(name)
    for m in members:
        if key in {norm(a) for a in (m.name, m.github, *m.aliases)}:
            return m
    return None
