"""Execute the PA5 test cases against the running product and record each result.

Starts the API on :8039 (disposable ``mentora_s4_browser_test`` database, scripted
Google and AI stand-ins) and the built web app on :3039, then drives them over HTTP
and in Chromium. Build the web app first: ``cd frontend && bun run build``.

    uv run --project backend python backend/tests/campaign/run.py --run 1
    ... run.py --only TC-03,TC-14-02      # by use case or by case, nothing recorded
    ... run.py --run 2 --live-ai          # also the paid Gemini cases (needs approval)

Results go to docs/test/evidence/PA5/run-<n>.json; scripts/test_docs.py renders them.
"""

import argparse
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DB_URL = "postgresql://postgres@127.0.0.1:55440/mentora_s4_browser_test"
sys.path[:0] = [str(HERE), str(HERE.parent), str(ROOT / "backend")]
os.environ |= {
    "DATABASE_URL": DB_URL,
    "MENTORA_DEMO_AUTH": "1",
    "MENTORA_GOOGLE_CLIENT_ID": "campaign",
    "MENTORA_GOOGLE_CLIENT_SECRET": "campaign",
    "MENTORA_RESOURCE_DIR": tempfile.mkdtemp(prefix="mentora-campaign-"),
}
for name in ("SUPABASE_URL", "SUPABASE_ANON_KEY", "MENTORA_USE_SUPABASE_STORAGE"):
    os.environ.pop(name, None)

import cases  # noqa: E402, F401 - registers every case
import psycopg  # noqa: E402
import uvicorn  # noqa: E402
from harness import CASES, WEB, World, execute  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

from mentora import main as app  # noqa: E402
from mentora.core.db import db  # noqa: E402

EVIDENCE = ROOT / "docs/test/evidence/PA5"


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()


def reset_database() -> None:
    with psycopg.connect(
        DB_URL.rsplit("/", 1)[0] + "/postgres", autocommit=True
    ) as conn:
        if not conn.execute(
            "SELECT 1 FROM pg_database WHERE datname='mentora_s4_browser_test'"
        ).fetchone():
            conn.execute("CREATE DATABASE mentora_s4_browser_test")
    app.initialize()
    with db() as conn:
        conn.execute("TRUNCATE users CASCADE")
    app.initialize()


def wait(url: str) -> None:
    for _ in range(150):
        try:
            with urllib.request.urlopen(url, timeout=2):
                return
        except OSError:
            time.sleep(0.2)
    raise SystemExit(f"{url} did not start")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run", type=int, help="record as run-<n>.json")
    parser.add_argument("--only", default="", help="comma-separated id prefixes")
    parser.add_argument("--live-ai", action="store_true", help="paid Gemini cases")
    args = parser.parse_args()
    wanted = tuple(filter(None, args.only.split(",")))
    chosen = [c for c in CASES if not wanted or c.id.startswith(wanted)]

    reset_database()
    api = uvicorn.Server(
        uvicorn.Config(app.app, host="127.0.0.1", port=8039, log_level="critical")
    )
    threading.Thread(target=api.run, daemon=True).start()
    web = subprocess.Popen(
        ["bun", "run", "start"],
        cwd=ROOT / "frontend",
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    results = []
    try:
        wait(WEB + "/api/health")
        shots = EVIDENCE if args.run else None
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as pw:
            world = World(browser=pw.chromium.launch(), shots=shots)
            app.auth.provider_factory = lambda: world.google
            for item in chosen:
                if item.needs == "live-ai" and not args.live_ai:
                    row = {"id": item.id, "status": "Not Run", "actual": "", "at": ""}
                else:
                    row = execute(world, item)
                results.append(row)
                if row["status"] != "Pass":
                    print(
                        f"{row['status']:8}{item.id} {item.title}\n        {row['actual']}"
                    )
    finally:
        os.killpg(web.pid, signal.SIGTERM)
        api.should_exit = True

    counts = {
        s: sum(r["status"] == s for r in results) for s in ("Pass", "Fail", "Not Run")
    }
    print(counts)
    if args.run:
        record = {
            "run": args.run,
            "commit": git("rev-parse", "--short", "HEAD"),
            "app_changes_uncommitted": bool(
                git(
                    "status",
                    "--porcelain",
                    "--",
                    "backend/mentora",
                    "backend/migrations",
                    "frontend/src",
                )
            ),
            "ai_model": os.getenv("MENTORA_AI_MODEL", "") if args.live_ai else "",
            "counts": counts,
            "results": results,
        }
        out = EVIDENCE / f"run-{args.run}.json"
        out.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    return 1 if counts["Fail"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
