"""Render the PA5 test cases, results and bug list into docs/test/*.md and specs/*/spec.md.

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
from details import DETAILS  # noqa: E402
from harness import CASES  # noqa: E402

EVIDENCE = ROOT / "docs/test/evidence/PA5"


def load(prefix: str) -> list[dict]:
    files = sorted(EVIDENCE.glob(f"{prefix}-*.json"), key=lambda p: int(p.stem.split("-")[1]))
    return [json.loads(p.read_text("utf-8")) for p in files]


RUNS, QUALITY = load("run"), load("quality")
RESULTS = [{r["id"]: r for r in run["results"]} for run in RUNS]
CHECKS = [{c["id"]: c | {"actual": c["result"], "at": q["at"]} for c in q["checks"]} for q in QUALITY]
DEFECTS = tomllib.loads((EVIDENCE / "bugs.toml").read_text("utf-8"))
COMMITS = tomllib.loads((EVIDENCE / "commits.toml").read_text("utf-8"))
BUGS, OUTSIDE = DEFECTS["bug"], DEFECTS["outside"]
REHEARSAL = DEFECTS.get("rehearsal", [])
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


def case_cards() -> str:
    """One formal card per case; the actual result comes from the last run."""
    parts = []
    for uc, name in FEATURES.items():
        parts.append(f"### {uc} {name}")
        for c in of(uc):
            kind, about, data = DETAILS[c.id]
            last = RESULTS[-1][c.id]
            rows = [
                ["Description", f"{about}."],
                ["Type and priority", f"{kind}, {c.priority}"],
                ["Related use case", f"{uc} {name}"],
                ["Precondition", c.given],
                ["Input data", data],
                ["Test steps", c.steps],
                ["Expected output", c.expected],
                ["Actual output", last["actual"]],
                ["Status", f"{last['status']} (run {RUNS[-1]['run']}, {last['at']})"],
            ]
            parts.append(table([c.id, c.title], rows))
    return "\n\n".join(parts)


def types() -> str:
    rows, total = [], Counter()
    for uc, name in FEATURES.items():
        n = Counter(DETAILS[c.id][0] for c in of(uc))
        total += n
        rows.append([f"{uc} {name}", n["Positive"], n["Negative"], n["Boundary"], sum(n.values())])
    rows.append(["Total", total["Positive"], total["Negative"], total["Boundary"], sum(total.values())])
    return table(["Use case", "Positive", "Negative", "Boundary", "All"], rows)


def quality() -> str:
    head = ["ID", "Kind", "Test", "Target", *(f"Run {q['run']}" for q in QUALITY)]
    rows = []
    for id, last in CHECKS[-1].items():
        cells = [f"{r[id]['status']}. {r[id]['result']}" if id in r else "—" for r in CHECKS]
        rows.append([id, last["kind"], last["name"], last["target"], *cells])
    return table(head, rows)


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
        rows.append(
            [run["run"], COMMITS.get(run["commit"], run["commit"]), f"{min(times)} to {max(times)[11:]}", sum(n.values()), n["Pass"], n["Fail"], n["Not Run"]]
        )
    return table(["Run", "Commit", "Executed (UTC+7)", "Cases", "Pass", "Fail", "Not run"], rows)


def summary() -> str:
    def cells(cases) -> list:
        out = [len(cases)]
        for run in range(len(RUNS)):
            n = Counter(status(run, c.id) for c in cases)
            out.append(f"{n['Pass']} / {n['Fail']}")
        return [*out, sum(status(-1, c.id) == "Not Run" for c in cases)]

    rows = [[f"{uc} {name}", *cells(of(uc))] for uc, name in FEATURES.items()]
    rows.append([f"Total: {len(FEATURES)} features", *cells(CASES)])
    return table(["Feature", "Cases", *(f"Run {r['run']} pass / fail" for r in RUNS), "Not run at the end"], rows)


def record() -> str:
    parts = []
    for uc, name in FEATURES.items():
        rows = []
        for c in of(uc):
            r = RESULTS[-1][c.id]
            rows.append([c.id, r["at"][:10], *(status(n, c.id) for n in range(len(RUNS))), r["actual"]])
        head = ["ID", "Date", *(f"Run {r['run']}" for r in RUNS), f"Actual result in run {RUNS[-1]['run']}"]
        parts += [f"### {uc} {name}", table(head, rows)]
    return "\n\n".join(parts)


def scenarios(uc: str) -> str:
    rows = [[c.id, c.given, c.steps, c.expected, RESULTS[-1][c.id]["status"]] for c in of(uc)]
    return table(["Case", "Given", "When", "Then", f"Run {RUNS[-1]['run']}"], rows)


def history(case_id: str) -> list[tuple[str, dict]]:
    """Every recorded result of a case or quality check, oldest first."""
    if case_id.startswith("NT-"):
        return [(f"quality run {q['run']}", r[case_id]) for q, r in zip(QUALITY, CHECKS) if case_id in r]
    return [(f"run {q['run']}", r[case_id]) for q, r in zip(RUNS, RESULTS) if case_id in r]


def bug_cases(bug: dict) -> list[str]:
    return [bug["case"], *bug.get("also_cases", [])]


def bug_index() -> str:
    rows = [[b["id"], ", ".join(bug_cases(b)), b["title"], b["severity"], bug_status(b)] for b in BUGS]
    return table(["Bug", "Failed case", "Description", "Severity", "Status"], rows)


def bug_status(bug: dict) -> str:
    targets = [bug["retest"]] if "retest" in bug else bug_cases(bug)
    return "Closed" if all(history(case_id)[-1][1]["status"] == "Pass" for case_id in targets) else "Open"


def bug_details() -> str:
    parts = []
    for b in BUGS:
        failed_parts, actual_parts, retest_parts = [], [], []
        for case_id in bug_cases(b):
            results = history(case_id)
            (found, first) = next(r for r in results if r[1]["status"] == "Fail" and r[0] == b.get("found", r[0]))
            failed_parts.append(f"{case_id}, {found}, {first['at']}")
            actual_parts.append(first["actual"] if len(bug_cases(b)) == 1 else f"{case_id}: {first['actual']}")
            retest_id = b.get("retest", case_id) if case_id == b["case"] else case_id
            (retest, last) = history(retest_id)[-1]
            retest_parts.append(f"{retest_id}, {retest}, {last['at']}: {last['status']}. {last['actual']}")
        rows = [
            ["Failed case", "; ".join(failed_parts)],
            ["Severity and status", f"{b['severity']}, {bug_status(b)}"],
            ["Steps to reproduce", b["steps"]],
            ["Expected result", b["expected"]],
            ["Actual result", "; ".join(actual_parts)],
            ["Cause", b["cause"]],
            ["Fix and regression test", b["fix"]],
            ["Retest", "; ".join(retest_parts)],
        ]
        parts += [f"### {b['id']}: {b['title']}", table(["Field", "Value"], rows)]
    return "\n\n".join(parts)


def rehearsal_defects() -> str:
    parts = []
    for r in REHEARSAL:
        rows = [
            ["Case and discovery", f"{r['case']}, {r['found']}"],
            ["Severity and status", f"{r['severity']}, {r['status']}"],
            ["Steps to reproduce", r["steps"]],
            ["Expected result", r["expected"]],
            ["Actual result", r["actual"]],
            ["Cause", r["cause"]],
            ["Fix", r["fix"]],
            ["Retest", r["retest"]],
        ]
        parts += [f"### {r['id']}: {r['title']}", table(["Field", "Value"], rows)]
    return "\n\n".join(parts)


def outside() -> str:
    rows = []
    cards = []
    for o in OUTSIDE:
        incident_id = o.get("id", "EXT-01")
        actuals = []
        for case_id in o["cases"]:
            bad = [(name, r["at"], r["actual"]) for name, r in history(case_id) if r["actual"].startswith("HTTP 503")]
            names = ", ".join(name.removeprefix("run ") for name, _, _ in bad)
            rows.append([incident_id, case_id, f"Runs {names}: {bad[-1][2]}", o["reason"]])
            actuals.append(f"{case_id} (runs {names}, e.g. {bad[0][1]}): {bad[-1][2]}")
        if "title" in o:
            card_rows = [
                ["Cases and runs", "; ".join(actuals)],
                ["Severity and status", f"{o['severity']}, {o['status']}"],
                ["Steps to reproduce", o["steps"]],
                ["Expected result", o["expected"]],
                ["Actual result", "; ".join(actuals)],
                ["Why outside Mentora", o["reason"]],
            ]
            cards += [f"#### {incident_id}: {o['title']}", table(["Field", "Value"], card_rows)]
    summary_table = table(["Incident", "Case", "Results", "Why this is not a Mentora defect"], rows)
    return "\n\n".join([summary_table, *cards])


def past_defects() -> str:
    head = ["ID", "Found", "Defect", "How it was found", "Severity", "Fix", "Test that guards it now"]
    return table(head, [[d[k] for k in ("id", "found", "title", "how", "severity", "fix", "guard")] for d in DEFECTS["past"]])


BLOCKS = {
    f.__name__: f
    for f in (case_cards, types, origins, coverage, runs, summary, record, quality, bug_index, bug_details, rehearsal_defects, outside, past_defects)
}


def main() -> int:
    explained = {case_id for b in BUGS for case_id in bug_cases(b)}
    failed = {i for run in (*RESULTS, *CHECKS) for i, r in run.items() if r["status"] == "Fail"}
    if missing := failed - explained - {c for o in OUTSIDE for c in o["cases"]}:
        sys.exit(f"Failed cases without a bug report: {sorted(missing)}")
    if not set(RESULTS[-1]) == {c.id for c in CASES} == set(DETAILS):
        sys.exit("The last run or details.py does not cover the current cases")
    stale = []
    documents = [ROOT / f"docs/test/{name}.md" for name in ("test_cases", "test_reports", "bug_report", "test_summary_report")]
    for path in documents + sorted(ROOT.glob("specs/*/spec.md")):
        old = path.read_text("utf-8")
        new = re.sub(
            r"(<!-- generated: (\w+)(?: (UC-\d\d))? -->\n).*?(\n<!-- /generated -->)",
            lambda m: f"{m[1]}\n{scenarios(m[3]) if m[3] else BLOCKS[m[2]]()}\n{m[4]}",
            old,
            flags=re.S,
        )
        if new != old:
            stale.append(path.relative_to(ROOT).as_posix())
            if "--check" not in sys.argv:
                path.write_text(new, "utf-8")
    print("Changed:" if "--check" not in sys.argv else "Stale:", stale or "nothing")
    return 1 if stale and "--check" in sys.argv else 0


if __name__ == "__main__":
    raise SystemExit(main())
