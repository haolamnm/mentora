"""Run the full local stack on Windows, macOS or Linux.

    uv run --project backend python scripts/dev.py            # production build (demo/rehearsal)
    uv run --project backend python scripts/dev.py --reload   # hot reload for development

Supabase (``DATABASE_URL`` in ``backend/.env``) -> FastAPI (:8039) -> Next.js (:3039).
Ctrl-C stops the API and web server this script started.
"""

import argparse
import os
import signal
import socket
import time
import urllib.request

from _common import ROOT, die, require, run, say, spawn, stop

API_PORT, WEB_PORT = 8039, 3039


def port_busy(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", port)) == 0


def wait_for_api(proc, timeout: int = 60) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            die("The API exited during startup; see its output above.")
        try:
            with urllib.request.urlopen(
                f"http://127.0.0.1:{API_PORT}/api/health", timeout=2
            ):
                return
        except OSError:
            time.sleep(1)
    die("API readiness timed out.")


def _interrupt(*_):
    raise KeyboardInterrupt


def main() -> None:
    # Ctrl-C, `kill`, or a closing terminal all trigger the same clean shutdown,
    # even when the parent shell started us with SIGINT ignored.
    signal.signal(signal.SIGINT, _interrupt)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _interrupt)
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--reload", action="store_true", help="uvicorn --reload + next dev"
    )
    parser.add_argument(
        "--skip-install", action="store_true", help="skip uv sync / bun install"
    )
    args = parser.parse_args()

    for tool in ("uv", "bun"):
        require(tool)
    for port in (API_PORT, WEB_PORT):
        if port_busy(port):
            die(f"Port {port} is already in use. Stop the other Mentora run first.")

    env_file = ROOT / "backend" / ".env"
    if not os.getenv("DATABASE_URL") and not env_file.is_file():
        die(
            "DATABASE_URL is not set. Copy backend/.env.example to backend/.env "
            "and paste the Supabase session-pooler connection string."
        )
    if not args.skip_install:
        run(["uv", "sync", "--project", "backend", "--frozen"])
        run(["bun", "install", "--frozen-lockfile"], cwd=ROOT / "frontend")
    if not args.reload:
        say("Building the frontend")
        run(["bun", "run", "build"], cwd=ROOT / "frontend")

    env = {**os.environ, "MENTORA_DEMO_AUTH": "1"}
    api_cmd = [
        "uv",
        "run",
        "--project",
        "backend",
        "uvicorn",
        "mentora.main:app",
        "--app-dir",
        "backend",
        "--host",
        "127.0.0.1",
        "--port",
        str(API_PORT),
    ]
    if args.reload:
        api_cmd += ["--reload", "--reload-dir", "backend/mentora"]
    # Optional project-only AI configuration; a generic inherited key never enables AI.
    if env_file.is_file():
        api_cmd += ["--env-file", "backend/.env"]

    api = spawn(api_cmd, env=env)
    web = None
    try:
        wait_for_api(api)
        say(f"API ready: http://127.0.0.1:{API_PORT}/docs")
        web = spawn(
            ["bun", "run", "dev" if args.reload else "start"], cwd=ROOT / "frontend"
        )
        say(f"Open http://127.0.0.1:{WEB_PORT}/learn  (demo accounts; Ctrl-C to stop)")
        while api.poll() is None and web.poll() is None:
            time.sleep(1)
        die("A server exited unexpectedly; see its output above.")
    except KeyboardInterrupt:
        say("Stopping")
    finally:
        for proc in (web, api):
            if proc:
                stop(proc)


if __name__ == "__main__":
    main()
