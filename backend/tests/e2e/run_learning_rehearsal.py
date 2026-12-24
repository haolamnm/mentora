"""Explicit test server, isolated DB and test-only provider; never a production mode.

Run from repository root: backend/.venv/bin/python backend/tests/run_learning_rehearsal.py
"""

import os
import sys
from pathlib import Path
from urllib.parse import urlsplit

import psycopg
import uvicorn

BACKEND = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(BACKEND), str(BACKEND / "tests")]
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
from fakes import TestProvider  # noqa: E402

from mentora import main  # noqa: E402
from mentora.core.db import db  # noqa: E402

if __name__ == "__main__":
    with psycopg.connect(
        TEST_URL.rsplit("/", 1)[0] + "/postgres", autocommit=True
    ) as conn:
        if not conn.execute(
            "SELECT 1 FROM pg_database WHERE datname='mentora_s4_browser_test'"
        ).fetchone():
            conn.execute("CREATE DATABASE mentora_s4_browser_test")
    main.initialize()
    with db() as conn:
        # Exact fixed disposable database name above, never the demo or dev DB.
        conn.execute("TRUNCATE bookings,slots,connections,sessions CASCADE")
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
    elif os.getenv("MENTORA_REHEARSAL_LIVE_AI") == "1":
        # Needs approval: the quiz journey with the real service and the key in backend/.env.
        from dotenv import load_dotenv

        from mentora.ai.adapter import configured_provider

        load_dotenv(BACKEND / ".env", override=False)
        main.learning.provider_factory = configured_provider
    else:
        main.learning.provider_factory = lambda: TestProvider()
    uvicorn.run(main.app, host="127.0.0.1", port=8039)
