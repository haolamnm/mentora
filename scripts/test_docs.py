"""Render the PA5 test cases, results and bug list into docs/test/*.md.

The Markdown keeps its hand-written text; only the parts between
``<!-- generated: name -->`` and ``<!-- /generated -->`` are replaced, so the tables
cannot disagree with the executed cases (backend/tests/campaign/cases.py) or with the
recorded runs (docs/test/evidence/PA5/).

    uv run --project backend python scripts/test_docs.py          # write
    uv run --project backend python scripts/test_docs.py --check  # fail when stale
"""

import json
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "backend" / p) for p in ("tests/campaign", "tests", "")]

import cases  # noqa: E402, F401 - registers every case
from harness import CASES  # noqa: E402

EVIDENCE = ROOT / "docs/test/evidence/PA5"
RUNS = [json.loads((EVIDENCE / f"run-{n}.json").read_text("utf-8")) for n in (1, 2)]
RESULTS = [{r["id"]: r for r in run["results"]} for run in RUNS]
BUGS = tomllib.loads((EVIDENCE / "bugs.toml").read_text("utf-8"))["bug"]
FEATURES = {
    "UC-01": "Sign in, onboard and sign out",
    "UC-02": "Discover and compare mentors",
    "UC-03": "Book and manage a session",
    "UC-04": "Collaborate in the study room",
    "UC-05": "End the session",
    "UC-06": "Publish profile, credentials and open times",
    "UC-07": "Share and access course resources",
    "UC-08": "Rate and review the mentor",
    "UC-09": "Track study progress",
    "UC-10": "Verify mentor credentials",
    "UC-11": "Moderate resources and manage the catalogue",
    "UC-12": "Request and answer a mentor connection",
    "UC-13": "Write a pre-session brief",
    "UC-14": "Generate and use AI revision",
    "UC-15": "Take part in the study feed",
    "UC-16": "Suspend and restore an account",
}


def table(head: list[str], rows: list[list[str]]) -> str:
    def line(cells):
        clean = (re.sub(r"([|<*])", r"\\\1", str(c)).replace("\n", " ") for c in cells)
        return "| " + " | ".join(clean) + " |"

    rule = "|" + " --- |" * len(head)
    return "\n".join([line(head), rule, *map(line, rows)])


def of(uc: str):
    return [c for c in CASES if c.uc == uc]


def status(run: int, case_id: str) -> str:
    return RESULTS[run].get(case_id, {}).get("status", "—")


def case_tables() -> str:
    parts = []
    for uc, name in FEATURES.items():
        rows = [[c.id, f"{c.title} ({c.priority})", c.given, c.steps, c.expected] for c in of(uc)]
        parts += [f"### {uc} {name}", table(["ID", "Title (priority)", "Precondition", "Steps", "Expected result"], rows)]
    return "\n\n".join(parts)


def origins() -> str:
    rows = [[c.id, c.source.removeprefix("refined: ")] for c in CASES if c.source.startswith("refined")]
    return table(["Case", "Generated test it refines"], rows)


def coverage() -> str:
    rows = []
    for uc, name in FEATURES.items():
        refined = sum(c.source.startswith("refined") for c in of(uc))
        rows.append([uc, name, len(of(uc)), refined, len(of(uc)) - refined])
    refined = sum(r[3] for r in rows)
    rows.append(["Total", "", len(CASES), refined, len(CASES) - refined])
    return table(["Use case", "Name", "Cases", "Refined from generated tests", "New"], rows)


def runs() -> str:
    rows = []
    for run in RUNS:
        times = [r["at"] for r in run["results"] if r["at"]]
        n = run["counts"]
        rows.append([run["run"], run["commit"], f"{min(times)} to {max(times)[11:]}", sum(n.values()), n["Pass"], n["Fail"], n["Not Run"]])
    return table(["Run", "Commit", "Executed (UTC+7)", "Cases", "Pass", "Fail", "Not run"], rows)


def summary() -> str:
    rows, total = [], Counter()
    for uc, name in FEATURES.items():
        n = Counter({"cases": len(of(uc))})
        for c in of(uc):
            for run in (0, 1):
                n[run, status(run, c.id)] += 1
        total += n
        rows.append([f"{uc} {name}", *counts(n)])
    rows.append([f"Total: {len(FEATURES)} features", *counts(total)])
    return table(["Feature", "Cases", "Run 1 pass", "Run 1 fail", "Run 2 pass", "Run 2 fail", "Not run"], rows)


def counts(n: Counter) -> list[int]:
    return [n["cases"], n[0, "Pass"], n[0, "Fail"], n[1, "Pass"], n[1, "Fail"], n[1, "Not Run"]]


def record() -> str:
    parts = []
    for uc, name in FEATURES.items():
        rows = []
        for c in of(uc):
            r = RESULTS[1][c.id]
            actual = r["actual"] or "Not executed: it needs the paid Gemini service."
            rows.append([c.id, r["at"][:10] or "—", status(0, c.id), r["status"], actual])
        parts += [f"### {uc} {name}", table(["ID", "Date", "Run 1", "Run 2", "Actual result in run 2"], rows)]
    return "\n\n".join(parts)


def bug_index() -> str:
    rows = [[b["id"], b["case"], b["title"], b["severity"], bug_status(b)] for b in BUGS]
    return table(["Bug", "Failed case", "Description", "Severity", "Status"], rows)


def bug_status(bug: dict) -> str:
    return "Closed" if status(1, bug["case"]) == "Pass" else "Open"


def bug_details() -> str:
    parts = []
    for b in BUGS:
        first, last = RESULTS[0][b["case"]], RESULTS[1][b["case"]]
        rows = [
            ["Failed case", f"{b['case']}, run 1, {first['at']}"],
            ["Severity and status", f"{b['severity']}, {bug_status(b)}"],
            ["Steps to reproduce", b["steps"]],
            ["Expected result", b["expected"]],
            ["Actual result", first["actual"]],
            ["Cause", b["cause"]],
            ["Fix and regression test", b["fix"]],
            ["Retest", f"Run 2, {last['at']}: {last['status']}. {last['actual']}"],
        ]
        parts += [f"### {b['id']}: {b['title']}", table(["Field", "Value"], rows)]
    return "\n\n".join(parts)


BLOCKS = {f.__name__: f for f in (case_tables, origins, coverage, runs, summary, record, bug_index, bug_details)}


def main() -> int:
    failed = {i for run in RESULTS for i, r in run.items() if r["status"] == "Fail"}
    if missing := failed - {b["case"] for b in BUGS}:
        sys.exit(f"Failed cases without a bug report: {sorted(missing)}")
    if set(RESULTS[1]) != {c.id for c in CASES}:
        sys.exit("run-2.json does not cover the current cases; execute run 2 again")
    stale = []
    for name in ("test_cases", "test_reports"):
        path = ROOT / f"docs/test/{name}.md"
        old = path.read_text("utf-8")
        new = re.sub(
            r"(<!-- generated: (\w+) -->\n).*?(\n<!-- /generated -->)",
            lambda m: f"{m[1]}\n{BLOCKS[m[2]]()}\n{m[3]}",
            old,
            flags=re.S,
        )
        if new != old:
            stale.append(path.name)
            if "--check" not in sys.argv:
                path.write_text(new, "utf-8")
    print("Changed:" if "--check" not in sys.argv else "Stale:", stale or "nothing")
    return 1 if stale and "--check" in sys.argv else 0


if __name__ == "__main__":
    raise SystemExit(main())
