"""One-time developer setup for Windows, macOS and Linux (Fedora).

    uv run --project backend python scripts/setup.py              # everything
    uv run --project backend python scripts/setup.py --skip-docker
    uv run --project backend python scripts/setup.py --browsers   # + Playwright Chromium

Safe to re-run. Installs dependencies from the lockfiles, links agent skills for
Claude Code, and starts the local PostgreSQL container.
"""

import argparse
import os
import subprocess

from _common import ROOT, WINDOWS, require, run, say, start_database


def link_claude_skills() -> None:
    """Expose .agents/skills (shared by Codex/Cursor/Copilot) to Claude Code too."""
    link, target = ROOT / ".claude" / "skills", ROOT / ".agents" / "skills"
    if link.exists() or link.is_symlink():
        say(".claude/skills already present")
        return
    link.parent.mkdir(exist_ok=True)
    try:
        os.symlink(os.path.relpath(target, link.parent), link, target_is_directory=True)
    except OSError:
        if not WINDOWS:
            raise
        # Symlinks need Developer Mode on Windows; a directory junction does not.
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(target)], check=True
        )
    say("Linked .claude/skills -> .agents/skills")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--skip-docker", action="store_true", help="don't start PostgreSQL"
    )
    parser.add_argument(
        "--browsers",
        action="store_true",
        help="install Playwright Chromium for e2e scripts",
    )
    args = parser.parse_args()

    for tool in ("git", "uv", "bun"):
        require(tool)
    say("Installing backend dependencies (uv, backend/uv.lock)")
    run(["uv", "sync", "--project", "backend", "--frozen"])
    say("Installing frontend dependencies (bun, frontend/bun.lock)")
    run(["bun", "install", "--frozen-lockfile"], cwd=ROOT / "frontend")
    if args.browsers:
        say("Installing Playwright Chromium")
        run(["uv", "run", "--project", "backend", "playwright", "install", "chromium"])
    link_claude_skills()
    if not args.skip_docker:
        start_database()
    say("Done. Next: uv run --project backend python scripts/dev.py --reload")


if __name__ == "__main__":
    main()
