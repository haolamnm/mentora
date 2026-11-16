"""Explicit test server, isolated DB and test-only provider; never a production mode.

Run from repository root: backend/.venv/bin/python backend/tests/e2e/run_learning_rehearsal.py

Set ``MENTORA_BROWSER_DATABASE_URL`` to a disposable Supabase database whose name
ends in ``_browser_test`` (never the app database).
"""

import os
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import psycopg
import uvicorn

BACKEND = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(BACKEND), str(BACKEND / "tests")]
TEST_URL = os.getenv("MENTORA_BROWSER_DATABASE_URL", "").strip()
if not TEST_URL:
    raise RuntimeError(
        "MENTORA_BROWSER_DATABASE_URL is not set; point it at a disposable "
        "Supabase database whose name ends in _browser_test"
    )
TEST_PARTS = urlsplit(TEST_URL)
TEST_DB = TEST_PARTS.path.lstrip("/")
if not TEST_DB.endswith("_browser_test") or TEST_DB == "postgres":
    raise RuntimeError(
        "Browser rehearsal requires a disposable *_browser_test database"
    )
ADMIN_URL = urlunsplit(TEST_PARTS._replace(path="/postgres"))
os.environ["DATABASE_URL"] = TEST_URL
os.environ["MENTORA_DEMO_AUTH"] = "1"
from fakes import TestProvider  # noqa: E402

from mentora import main  # noqa: E402
from mentora.core.db import db  # noqa: E402

if __name__ == "__main__":
    with psycopg.connect(ADMIN_URL, autocommit=True) as conn:
        if not conn.execute(
            "SELECT 1 FROM pg_database WHERE datname=%s", (TEST_DB,)
        ).fetchone():
            conn.execute(f'CREATE DATABASE "{TEST_DB}"')
    main.initialize()
    with db() as conn:
        # Exact disposable suffix above, never the demo or app database.
        conn.execute("TRUNCATE bookings,slots,sessions CASCADE")
    main.initialize()
    if os.getenv("MENTORA_REHEARSAL_FAIL_FIRST") == "1":
        # FG5-2 rehearsal: the first provider call fails like an outage, later calls succeed.
        from mentora.ai.adapter import ProviderError

        state = {"failed": False}

        def flaky():
            provider = TestProvider()
            real = provider.generate

            def generate(notes):
                if not state["failed"]:
                    state["failed"] = True
                    raise ProviderError("provider_unavailable")
                return real(notes)

            provider.generate = generate
            return provider

        main.learning.provider_factory = flaky
    else:
        main.learning.provider_factory = lambda: TestProvider()
    uvicorn.run(main.app, host="127.0.0.1", port=8039)
