"""Non-functional tests: performance, load, stress, endurance, recovery, accessibility
and browser compatibility, against the built product on a disposable database.

The API runs as its own process, as in production. Build the web app first.

    uv run --project backend python backend/tests/campaign/quality.py             # all parts
    ... quality.py --only search,race     # some parts, nothing recorded
    ... quality.py --record 1             # write docs/test/evidence/PA5/quality-1.json

Needs Firefox and WebKit for ``browsers``: uv run playwright install firefox webkit
"""

import argparse
import asyncio
import json
import os
import platform
import random
import re
import signal
import statistics
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone

import httpx
import psycopg
import run  # sets the environment for the disposable database, before the app is imported
from harness import WEB, World

from mentora.core.db import act_as, db
from mentora.core.security import SESSION_COOKIE

API = "http://127.0.0.1:8039"
PROFILES = 5000
CHECKS: list[dict] = []


def record(id, kind, name, target, result, ok, **data):
    CHECKS.append(
        {
            "id": id,
            "kind": kind,
            "name": name,
            "target": target,
            "result": result,
            "status": "Pass" if ok else "Fail",
            "data": data,
        }
    )
    print(f"{'Pass' if ok else 'FAIL':5}{id} {name}: {result}", flush=True)


def start_api() -> subprocess.Popen:
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "mentora.main:app",
            "--port",
            "8039",
            "--log-level",
            "critical",
        ],
        cwd=run.ROOT / "backend",
        env={**os.environ, "MENTORA_DB_POOL": "20"},  # as a long-running server
        start_new_session=True,
    )
    run.wait(API + "/api/health")
    return process


def percentile(values, share) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(len(ordered) * share))] * 1000


def cookie(user) -> dict:
    return {"Cookie": f"{SESSION_COOKIE}={user.token}"}


def seed_mentors(count: int, prefix: str) -> None:
    """Published mentors with realistic text; every tenth has three open times."""
    topics = ["AVL trees", "heaps", "graphs", "integrals", "IELTS speaking", "physics"]
    with db() as conn, conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO users(id,name,role,email,onboarded_at) VALUES (%s,%s,'mentor',%s,now())",
            [
                (f"{prefix}{n}", f"Mentor {n}", f"{prefix}{n}@example.test")
                for n in range(count)
            ],
        )
        cur.executemany(
            "INSERT INTO mentor_profiles(user_id,bio,courses,subjects,school_level,published) VALUES (%s,%s,%s,%s,'university',true)",
            [
                (
                    f"{prefix}{n}",
                    f"I explain {random.choice(topics)} with drawings and past papers.",
                    [f"cs{100 + n % 60}"],
                    ["computer science"],
                )
                for n in range(count)
            ],
        )
        cur.executemany(
            "INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES (%s,%s,now()+make_interval(hours=>%s),now()+make_interval(hours=>%s))",
            [
                (f"{prefix}{n}-{k}", f"{prefix}{n}", 24 + 2 * k, 25 + 2 * k)
                for n in range(0, count, 10)
                for k in range(3)
            ],
        )
        cur.execute("ANALYZE")


READS = ["/api/me", "/api/bookings", "/api/feed", "/api/slots", "/api/connections"]


async def load(users, workers: int, seconds: float) -> dict:
    """``workers`` people click without pause: mostly reads, some searches and posts."""
    times, errors = [], []
    limits = httpx.Limits(max_connections=workers)
    async with httpx.AsyncClient(base_url=API, timeout=30, limits=limits) as client:
        end = time.monotonic() + seconds

        async def person(n):
            headers = cookie(users[n % len(users)])
            dice = random.Random(n)
            while time.monotonic() < end:
                draw = dice.random()
                began = time.monotonic()
                try:
                    if draw < 0.05:
                        answer = await client.post(
                            "/api/posts",
                            json={"kind": "question", "body": "Load test", "tags": []},
                            headers=headers,
                        )
                    elif draw < 0.25:
                        answer = await client.get(
                            "/api/mentors",
                            params={"course": "cs101", "goal": "AVL trees"},
                            headers=headers,
                        )
                    else:
                        answer = await client.get(dice.choice(READS), headers=headers)
                    if answer.status_code >= 400:
                        errors.append(answer.status_code)
                except httpx.HTTPError as ex:
                    errors.append(type(ex).__name__)
                times.append(time.monotonic() - began)

        began = time.monotonic()
        await asyncio.gather(*(person(n) for n in range(workers)))
        spent = time.monotonic() - began
    return {
        "workers": workers,
        "requests": len(times),
        "per_second": round(len(times) / spent),
        "p50_ms": round(percentile(times, 0.5)),
        "p95_ms": round(percentile(times, 0.95)),
        "errors": len(errors),
        "error_kinds": sorted({str(e) for e in errors}),
    }


def part_load(w: World, api) -> None:
    seed_mentors(200, "load-")
    users = [w.user() for _ in range(20)]
    asyncio.run(load(users, 5, 1.5))  # warm up
    steps = [
        asyncio.run(load(users, workers, 4)) for workers in (1, 5, 10, 25, 50, 100)
    ]
    ten = steps[2]
    record(
        "NT-02",
        "Load",
        "10 people clicking without pause",
        "p95 under 500 ms, no error",
        f"p95 {ten['p95_ms']} ms, {ten['per_second']} requests/s, {ten['errors']} errors",
        ten["p95_ms"] < 500 and not ten["errors"],
        steps=steps,
    )
    heavy = asyncio.run(load(users, 200, 5))
    after = asyncio.run(load(users, 1, 1.5))
    record(
        "NT-03",
        "Stress",
        "200 people clicking without pause, then one",
        "Overload makes answers slow, not wrong; normal speed returns",
        f"Overload: {heavy['errors']} errors in {heavy['requests']} requests, p95 {heavy['p95_ms']} ms. After: p95 {after['p95_ms']} ms",
        not heavy["errors"] and after["p95_ms"] < 500,
        overload=heavy,
        after=after,
    )


def part_race(w: World, api) -> None:
    mentor = w.mentor()
    learners = [w.user() for _ in range(50)]
    for learner in learners:
        w.connect(learner, mentor)

    async def together(calls):
        async with httpx.AsyncClient(base_url=API, timeout=60) as client:
            return [
                r.status_code
                for r in await asyncio.gather(
                    *(
                        client.request(m, p, json=b, headers=cookie(u))
                        for u, m, p, b in calls
                    )
                )
            ]

    winners = []
    for round_ in range(5):
        slot = w.slot(mentor, hours=48 + 3 * round_)
        codes = asyncio.run(
            together([(u, "POST", f"/api/slots/{slot}/hold", None) for u in learners])
        )
        winners.append((codes.count(200), codes.count(409)))
    record(
        "NT-04",
        "Stress",
        "50 learners take the same time at once, 5 rounds",
        "Exactly one succeeds in each round; 49 get HTTP 409",
        f"Winners per round: {[a for a, _ in winners]}; refused: {[b for _, b in winners]}",
        all(pair == (1, 49) for pair in winners),
    )
    learner, _, _, room = w.booked()
    body = {
        "expected_version": 0,
        "notes": "x" * 12000,
        "whiteboard": {"version": 2, "background": "dots", "elements": []},
    }
    codes = asyncio.run(
        together([(learner, "PUT", f"/api/workspaces/{room}/notes", body)] * 40)
    )
    versions = w.sql(
        "SELECT count(*) AS n FROM workspace_versions WHERE workspace_id=%s", (room,)
    )[0]["n"]
    record(
        "NT-05",
        "Stress",
        "40 saves of the same version with the largest notes",
        "One save; 39 conflicts; one stored version",
        f"{codes.count(200)} saved, {codes.count(409)} conflicts, {versions} stored",
        (codes.count(200), codes.count(409), versions) == (1, 39, 1),
    )


def part_endurance(w: World, api) -> None:
    def memory() -> int:
        out = subprocess.run(
            ["ps", "-o", "rss=", "-p", str(api.pid)], capture_output=True, text=True
        )
        return round(int(out.stdout) / 1024)

    users = [w.user() for _ in range(10)]
    asyncio.run(load(users, 10, 3))
    before = memory()
    parts = [asyncio.run(load(users, 10, 15)) for _ in range(3)]
    after = memory()
    record(
        "NT-06",
        "Endurance",
        "45 seconds of constant use by 10 people",
        "No error; the last 15 s are at most 1.5 times slower than the first; memory grows by less than 50 MB",
        f"{sum(p['requests'] for p in parts)} requests, {sum(p['errors'] for p in parts)} errors, median {[p['p50_ms'] for p in parts]} ms, memory {before} to {after} MB",
        not any(p["errors"] for p in parts)
        and parts[2]["p50_ms"] <= 1.5 * max(parts[0]["p50_ms"], 1)
        and after - before < 50,
        parts=parts,
    )


def part_search(w: World, api) -> None:
    seed_mentors(PROFILES, "search-")
    learner = w.user()
    with httpx.Client(base_url=API, timeout=60, headers=cookie(learner)) as client:

        def measure(**params):
            times = []
            for _ in range(20):
                began = time.monotonic()
                assert client.get("/api/mentors", params=params).status_code == 200
                times.append(time.monotonic() - began)
            return round(statistics.median(times) * 1000), round(
                percentile(times, 0.95)
            )

        course = measure(course="cs101", goal="AVL trees")
        everyone = measure(goal="AVL trees")
    record(
        "NT-01",
        "Performance",
        f"Mentor search among {PROFILES:,} published profiles",
        "p95 under 300 ms (NFR-05)",
        f"With a course: median {course[0]} ms, p95 {course[1]} ms. Whole catalogue: median {everyone[0]} ms, p95 {everyone[1]} ms",
        max(course[1], everyone[1]) < 300,
        course=course,
        everyone=everyone,
    )


def part_recovery(w: World, api) -> None:
    user = w.user()
    confirmed = []
    with httpx.Client(base_url=API, timeout=5, headers=cookie(user)) as client:
        deadline = time.monotonic() + 1.5
        killed = False
        while True:
            if not killed and time.monotonic() > deadline:
                os.killpg(api.pid, signal.SIGKILL)
                api.wait()
                killed = True
            try:
                made = client.post(
                    "/api/posts",
                    json={"kind": "question", "body": f"p{len(confirmed)}"},
                )
            except httpx.HTTPError:
                break
            if made.status_code == 201:
                confirmed.append(made.json()["id"])
    began = time.monotonic()
    fresh = start_api()
    seconds = time.monotonic() - began
    stored = {
        str(r["id"])
        for r in w.sql("SELECT id FROM posts WHERE author_id=%s", (user.id,))
    }
    signed_in = httpx.get(API + "/api/me", headers=cookie(user)).status_code
    lost = len(set(confirmed) - stored)
    record(
        "NT-07",
        "Recovery",
        "The API process is killed while a person is posting",
        "No confirmed post is lost; the session still works; back within 10 s",
        f"{len(confirmed)} confirmed, {lost} lost; back in {seconds:.1f} s; the old session answers HTTP {signed_in}",
        not lost and len(confirmed) > 5 and signed_in == 200 and seconds < 10,
    )
    api.__dict__.update(fresh.__dict__)  # the caller stops the new process


PAGES = {
    "learner": [
        "/discover",
        "/booking",
        "/feed",
        "/resources",
        "/progress",
        "/connections",
    ],
    "mentor": ["/profile", "/credentials"],
    "admin": ["/admin", "/admin/accounts", "/admin/resources"],
    "": ["/", "/login"],
}


def part_browsers(w: World, api) -> None:
    from axe_playwright_python.sync_playwright import Axe
    from playwright.sync_api import sync_playwright

    learner, mentor, _, room = w.booked()
    people = {"learner": learner, "mentor": mentor, "admin": w.user("admin"), "": None}
    pages = {k: list(v) for k, v in PAGES.items()}
    pages["learner"].append(f"/study-room?workspace={room}")
    broken, serious, paints = [], [], {}
    with sync_playwright() as pw:
        for name in ("chromium", "firefox", "webkit"):
            w.browser = getattr(pw, name).launch()
            for role, paths in pages.items():
                page = w.page(people[role])
                errors = []
                page.on("pageerror", lambda e, errors=errors: errors.append(str(e)))
                for path in paths:
                    errors.clear()
                    label = path.split("?")[0]
                    page.goto(WEB + path)
                    page.locator("h1, h2").first.wait_for(timeout=15000)
                    page.wait_for_timeout(
                        700
                    )  # booking and study room poll, so never idle
                    if errors:
                        broken.append(f"{name} {label}: {errors[0][:120]}")
                    if name == "chromium":
                        for v in Axe().run(page).response["violations"]:
                            if v["impact"] in ("serious", "critical"):
                                targets = [n["target"][0] for n in v["nodes"]]
                                serious.append(
                                    f"{label}: {v['id']} ({len(targets)}) {targets[:3]}"
                                )
                        page.goto(WEB + path)
                        page.wait_for_timeout(700)
                        paints[label] = round(
                            page.evaluate(
                                "performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? -1"
                            )
                        )
                page.context.close()
            # One real action in each browser, not only page loads.
            page = w.page(learner)
            page.goto(WEB + "/feed")
            text = f"Posted from {name}"
            page.locator("textarea").first.fill(text)
            page.get_by_role("button", name="Post", exact=True).click()
            page.get_by_text(text).first.wait_for()
            w.browser.close()
    count = sum(map(len, pages.values()))
    record(
        "NT-08",
        "Compatibility",
        f"{count} pages and one post in Chromium, Firefox and WebKit",
        "Every page opens without a script error; the post appears",
        f"{len(broken)} problems" + (f": {broken}" if broken else ""),
        not broken,
        problems=broken,
    )
    record(
        "NT-09",
        "Accessibility",
        f"axe-core scan of {count} pages",
        "No serious or critical violation",
        f"{len(serious)} rules violated" + (f": {serious}" if serious else ""),
        not serious,
        violations=serious,
    )
    slowest = max(paints, key=paints.get)
    record(
        "NT-10",
        "Performance",
        "First contentful paint, production build on this computer",
        "Under 1.5 s on every page (NFR-05, local only)",
        f"Slowest: {slowest} {paints[slowest]} ms",
        max(paints.values()) < 1500,
        paints=paints,
    )


def part_backup(w: World, api) -> None:
    """Dump the database, restore it under another name, compare, and use the copy."""
    copy = "mentora_s4_restore_test"
    base = run.DB_URL.rsplit("/", 1)[0]
    inside = ["docker", "compose", "exec", "-T", "db"]

    def pg(*command, data=None) -> bytes:
        done = subprocess.run(
            [*inside, *command], cwd=run.ROOT, input=data, capture_output=True
        )
        assert done.returncode == 0, done.stderr.decode()[-300:]
        return done.stdout

    def state(url) -> dict:
        with psycopg.connect(url) as conn:
            tables = [
                r[0]
                for r in conn.execute(
                    "SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY 1"
                )
            ]
            rows = {
                t: conn.execute(
                    f"SELECT count(*), md5(coalesce(string_agg(x::text, '|' ORDER BY x::text), '')) FROM \"{t}\" x"
                ).fetchone()
                for t in tables
            }
            rules = conn.execute(
                "SELECT (SELECT count(*) FROM pg_policies), (SELECT count(*) FROM pg_indexes WHERE schemaname='public')"
            ).fetchone()
        return {"tables": rows, "rules": rules}

    learner, mentor, _, room = w.booked()
    w.save(learner, room, 0, "Phép quay LR cần hai bước.")
    before = state(run.DB_URL)
    began = time.monotonic()
    dump = pg("pg_dump", "-U", "postgres", "-Fc", run.DB_URL.rsplit("/", 1)[1])
    try:
        pg("dropdb", "-U", "postgres", "--if-exists", "--force", copy)
        pg("createdb", "-U", "postgres", copy)
        pg("pg_restore", "-U", "postgres", "--exit-on-error", "-d", copy, data=dump)
        seconds = time.monotonic() - began
        after = state(f"{base}/{copy}")
        # The restored rules still separate people: an outsider sees no notes.
        with psycopg.connect(f"{base}/{copy}") as conn:
            seen = []
            for person in (learner, w.user()):
                act_as(conn, person.id)
                seen.append(
                    conn.execute(
                        "SELECT count(*) FROM workspace_versions WHERE workspace_id=%s",
                        (room,),
                    ).fetchone()[0]
                )
                conn.rollback()
    finally:
        pg("dropdb", "-U", "postgres", "--if-exists", "--force", copy)
    rows = sum(n for n, _ in before["tables"].values())
    record(
        "NT-11",
        "Recovery",
        "Backup with pg_dump, restore as a new database",
        "Every table, index and access rule is the same; only participants read the room",
        f"{len(before['tables'])} tables, {rows} rows, {before['rules'][0]} access rules; {'identical' if before == after else 'different'} after {seconds:.1f} s; saved notes visible to participant and outsider: {seen}",
        before == after and seen == [1, 0],
        dump_bytes=len(dump),
    )


# Notes a real learner could save: subject, language, length, and words that must survive.
NOTES = {
    "calculus": (
        "The derivative of x^2 is 2x. The integral of 2x is x^2 + C. The product rule: (uv)' = u'v + uv'.",
        r"derivative|integral|product rule",
    ),
    "vietnamese": (
        "Quang hợp diễn ra ở lục lạp. Cây dùng ánh sáng, nước và CO2 để tạo glucose và O2.",
        r"quang hợp|lục lạp|photosynthesis|chloroplast",
    ),
    "ielts": (
        "IELTS Speaking part 2: one minute to prepare, up to two minutes to talk. Use linking words. Give one real example.",
        r"part 2|minute|linking|example",
    ),
    "wrong fact": (
        "Our notes say: bubble sort is O(n log n) in the worst case. It swaps neighbours that are in the wrong order.",
        r"bubble sort|swap|neighbo",
    ),
    "very short": ("Stack: last in, first out.", r"stack|last in|lifo"),
    "long": (
        "Heap sort builds a max heap, then moves the root to the end and repairs the heap. "
        * 60,
        r"heap",
    ),
}


def part_ai(w: World, api) -> None:
    """Real answers for different notes. The texts are kept for a person to read."""
    from concurrent.futures import ThreadPoolExecutor

    from dotenv import load_dotenv
    from harness import HERE_ENV

    load_dotenv(HERE_ENV, override=False)
    from mentora.ai.adapter import ProviderError, configured_provider

    def ask(item):
        name, (notes, words) = item
        provider = configured_provider()
        for _ in range(3):
            began = time.monotonic()
            try:
                answer = provider.generate(notes)
                break
            except ProviderError as ex:
                answer = ex.code
                time.sleep(5)
        seconds = round(time.monotonic() - began, 1)
        if isinstance(answer, str):
            return name, {"ok": False, "error": answer, "seconds": seconds}
        off = [s for s in answer.summary if not re.search(words, s, re.I)]
        return name, {
            "ok": len(off) < len(answer.summary),
            "seconds": seconds,
            "points_without_a_key_word": off,
            "content": answer.model_dump(),
        }

    with ThreadPoolExecutor(2) as pool:
        answers = dict(pool.map(ask, NOTES.items()))
    good = [n for n, a in answers.items() if a["ok"]]
    record(
        "NT-12",
        "AI quality",
        "Real Gemini revision for six different notes",
        "Every answer has the full form and a summary about the notes",
        f"{len(good)} of {len(answers)} with {os.environ['MENTORA_AI_MODEL']}; slowest {max(a['seconds'] for a in answers.values())} s"
        + "".join(
            f"; {n}: {a.get('error', 'off topic')}"
            for n, a in answers.items()
            if not a["ok"]
        ),
        len(good) == len(answers),
        model=os.environ["MENTORA_AI_MODEL"],
        answers=answers,
    )


PARTS = {
    "load": part_load,
    "race": part_race,
    "browsers": part_browsers,
    "search": part_search,
    "recovery": part_recovery,
    "backup": part_backup,
    "ai": part_ai,
    "endurance": part_endurance,
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", default="", help="comma-separated parts")
    parser.add_argument(
        "--live-ai", action="store_true", help="also the real Gemini service"
    )
    parser.add_argument("--record", type=int, help="write quality-<n>.json")
    args = parser.parse_args()
    chosen = args.only.split(",") if args.only else list(PARTS)
    if not args.live_ai:  # needs approval: it uses the key in backend/.env
        chosen = [name for name in chosen if name != "ai"]

    began = datetime.now(timezone(timedelta(hours=7))).strftime("%Y-%m-%d %H:%M:%S")
    run.reset_database()
    api = start_api()
    web = subprocess.Popen(
        ["bun", "run", "start"],
        cwd=run.ROOT / "frontend",
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        run.wait(WEB + "/api/health")
        world = World()
        for name in chosen:
            PARTS[name](world, api)
    finally:
        os.killpg(web.pid, signal.SIGTERM)
        os.killpg(api.pid, signal.SIGTERM)
    if args.record:
        out = run.EVIDENCE / f"quality-{args.record}.json"
        body = {
            "run": args.record,
            "commit": run.git("rev-parse", "--short", "HEAD"),
            "at": began,
            "platform": f"{platform.system()} {platform.machine()}, {os.cpu_count()} processors; API, web and database on the same computer",
            "checks": sorted(CHECKS, key=lambda c: c["id"]),
        }
        out.write_text(json.dumps(body, indent=1, ensure_ascii=False) + "\n")
    return 1 if any(c["status"] == "Fail" for c in CHECKS) else 0


if __name__ == "__main__":
    raise SystemExit(main())
