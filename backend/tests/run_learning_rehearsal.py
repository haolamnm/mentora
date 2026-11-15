"""Explicit test server, isolated DB and test-only provider; never a production mode.

Run from repository root: backend/.venv/bin/python backend/tests/run_learning_rehearsal.py
"""

import os
from pathlib import Path
import sys
from urllib.parse import urlsplit

import psycopg
import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
TEST_URL = os.getenv(
    "MENTORA_BROWSER_DATABASE_URL",
    "postgresql://postgres@127.0.0.1:55439/mentora_s4_browser_test",
)
if (
    urlsplit(TEST_URL).path != "/mentora_s4_browser_test"
    or urlsplit(TEST_URL).hostname != "127.0.0.1"
):
    raise RuntimeError("Browser rehearsal requires its exact local disposable database")
os.environ["DATABASE_URL"] = TEST_URL
os.environ["MENTORA_DEMO_AUTH"] = "1"
from learning_fixtures import TestProvider  # noqa: E402
import app  # noqa: E402

if __name__ == "__main__":
    with psycopg.connect(
        TEST_URL.rsplit("/", 1)[0] + "/postgres", autocommit=True
    ) as conn:
        if not conn.execute(
            "SELECT 1 FROM pg_database WHERE datname='mentora_s4_browser_test'"
        ).fetchone():
            conn.execute("CREATE DATABASE mentora_s4_browser_test")
    app.initialize()
    with app.db() as conn:
        # Exact fixed disposable database name above, never the demo or dev DB.
        conn.execute("TRUNCATE bookings,slots,sessions CASCADE")
    app.initialize()
    app.learning.provider_factory = lambda: TestProvider()
    uvicorn.run(app.app, host="127.0.0.1", port=8039)
