"""Opt-in live provider/API/DB smoke. Never collected by pytest or run automatically.

Requires explicit project-scoped AI configuration in environment or backend/.env.
Uses one provider call with synthetic notes and only a disposable Supabase
database whose name ends in ``_live_test`` (never the app database).
"""

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from uuid import uuid4

import psycopg
from dotenv import load_dotenv
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "backend"))
NOTES = """An AVL tree is a binary search tree. Each node stores a height. A node's
balance factor equals left-subtree height minus right-subtree height. A balanced
node has a balance factor of -1, 0, or 1. A rotation locally rewires pointers while
preserving in-order key order. A single rotation takes constant time. A left-right
imbalance requires a left rotation on the left child, then a right rotation on the
unbalanced node. These notes are synthetic revision material, not an assignment."""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run",
        action="store_true",
        required=True,
        help="Explicitly enable one live provider request",
    )
    parser.add_argument(
        "--database-url",
        default=os.getenv("MENTORA_LIVE_DATABASE_URL", ""),
        help="disposable Supabase URL whose database name ends in _live_test",
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not args.database_url:
        parser.error(
            "pass --database-url or set MENTORA_LIVE_DATABASE_URL; the database "
            "name must end in _live_test"
        )
    uri = urlsplit(args.database_url)
    database = uri.path.lstrip("/")
    if (
        not database.endswith("_live_test")
        or database == "postgres"
        or uri.query.find("sslmode=disable") >= 0
    ):
        parser.error("Use a disposable Supabase database whose name ends in _live_test")
    load_dotenv(ROOT / "backend/.env", override=False)
    os.environ["DATABASE_URL"] = args.database_url
    os.environ["MENTORA_DEMO_AUTH"] = "1"
    from mentora import main
    from mentora.ai.adapter import configured_provider
    from mentora.core.db import db

    provider = configured_provider()
    calls = []

    class CountedProvider:
        name = provider.name
        model = provider.model

        def generate(self, notes):
            calls.append(1)
            return provider.generate(notes)

    main.learning.provider_factory = CountedProvider
    admin_url = urlunsplit(uri._replace(path="/postgres"))
    with psycopg.connect(admin_url, autocommit=True) as conn:
        if not conn.execute(
            "SELECT 1 FROM pg_database WHERE datname=%s", (database,)
        ).fetchone():
            conn.execute(f'CREATE DATABASE "{database}"')
    main.initialize()
    with db() as conn:
        conn.execute("TRUNCATE bookings,slots,sessions CASCADE")
    main.initialize()
    started = time.monotonic()
    with TestClient(main.app) as client:

        def check(response, expected=200):
            assert response.status_code == expected, (
                f"HTTP {response.status_code}: {response.text[:300]}"
            )
            return response.json()

        check(client.post("/api/demo/login", json={"user_id": "learner-tri"}))
        slot = check(client.get("/api/slots"))[0]["id"]
        check(client.post(f"/api/slots/{slot}/hold"))
        booking = check(
            client.post(
                "/api/bookings",
                json={"slot_id": slot, "topic": "Synthetic live AVL revision"},
            ),
            201,
        )
        wid = booking["workspace_id"]
        check(
            client.put(
                f"/api/workspaces/{wid}/notes",
                json={"expected_version": 0, "notes": NOTES},
            )
        )
        for user in ["learner-tri", "mentor-hao"]:
            check(client.post("/api/demo/login", json={"user_id": user}))
            check(
                client.put(f"/api/workspaces/{wid}/ai-consent", json={"allowed": True})
            )
        check(client.post("/api/demo/login", json={"user_id": "learner-tri"}))
        check(client.post(f"/api/workspaces/{wid}/complete"))
        payload = {"request_id": str(uuid4()), "source_version": 1}
        asset = check(client.post(f"/api/workspaces/{wid}/revisions", json=payload))
        cached = check(client.post(f"/api/workspaces/{wid}/revisions", json=payload))
        assert cached == asset and len(calls) == 1
        assert asset["source_sha256"] == hashlib.sha256(NOTES.encode()).hexdigest()
        with TestClient(main.app) as restarted:
            restarted.cookies.update(client.cookies)
            snapshot = check(restarted.get(f"/api/workspaces/{wid}"))
            assert (
                snapshot["completed_at"]
                and snapshot["notes"] == NOTES
                and snapshot["revisions"][0] == asset
            )
        result = {
            "checked_on": time.strftime("%Y-%m-%d"),
            "synthetic_notes": NOTES,
            "provider": provider.name,
            "model": provider.model,
            "provider_calls": len(calls),
            "elapsed_seconds": round(time.monotonic() - started, 3),
            "idempotent_retry": True,
            "persisted_after_client_restart": True,
            "asset": asset,
        }
        if args.output:
            args.output.write_text(
                json.dumps(result, ensure_ascii=False, indent=2) + "\n"
            )
        print(
            json.dumps(
                {
                    k: v
                    for k, v in result.items()
                    if k not in ("asset", "synthetic_notes")
                }
            )
        )
        print(
            "Live structured content:",
            len(asset["content"]["summary"]),
            "summary items;",
            len(asset["content"]["plan"]),
            "plan days;",
            len(asset["content"]["quiz"]),
            "MCQs;",
            len(asset["content"]["flashcards"]),
            "flashcards",
        )


if __name__ == "__main__":
    main()
