"""One-time developer setup for Windows, macOS and Linux (Fedora).

    uv run --project backend python scripts/setup.py              # everything
    uv run --project backend python scripts/setup.py --browsers   # + Playwright Chromium

Safe to re-run. Installs dependencies from the lockfiles and links agent skills
for Claude Code. The database is Supabase; copy ``backend/.env.example`` to
``backend/.env`` and paste the session-pooler connection string.
"""

import argparse
import os
import subprocess

from _common import ROOT, WINDOWS, require, run, say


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
    if not (ROOT / "backend" / ".env").is_file():
        say(
            "backend/.env is missing: copy backend/.env.example to backend/.env "
            "and paste the Supabase session-pooler URL"
        )
    say("Done. Next: uv run --project backend python scripts/dev.py --reload")


if __name__ == "__main__":
    main()
