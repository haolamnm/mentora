"""Cross-platform helpers shared by setup.py and dev.py (standard library only)."""

import os
import platform
import shutil
import signal
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = os.name == "nt"

INSTALL_HINTS = {
    "Windows": {
        "git": "winget install Git.Git",
        "uv": "winget install astral-sh.uv",
        "bun": "winget install Oven-sh.Bun",
    },
    "Darwin": {
        "git": "xcode-select --install",
        "uv": "brew install uv",
        "bun": "brew install oven-sh/bun/bun",
    },
    "Linux": {
        "git": "sudo dnf install git",
        "uv": "curl -LsSf https://astral.sh/uv/install.sh | sh",
        "bun": "curl -fsSL https://bun.sh/install | bash",
    },
}


def say(msg: str) -> None:
    print(f"==> {msg}", flush=True)


def die(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def require(tool: str) -> str:
    path = shutil.which(tool)
    if not path:
        hint = INSTALL_HINTS.get(platform.system(), {}).get(tool, "")
        die(f"'{tool}' not found on PATH. Install it: {hint}")
    return path


def run(cmd: list[str], cwd: Path = ROOT, check: bool = True, **kw):
    """Run a command; resolve the executable so .exe/.cmd shims work on Windows."""
    exe = shutil.which(cmd[0]) or cmd[0]
    return subprocess.run([exe, *cmd[1:]], cwd=cwd, check=check, **kw)


def spawn(cmd: list[str], cwd: Path = ROOT, env=None) -> subprocess.Popen:
    """Start a long-running process in its own group so we can stop its whole tree."""
    exe = shutil.which(cmd[0]) or cmd[0]
    kw = (
        {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
        if WINDOWS
        else {"start_new_session": True}
    )
    return subprocess.Popen([exe, *cmd[1:]], cwd=cwd, env=env, **kw)


def stop(proc: subprocess.Popen) -> None:
    """Stop a process we started and its children. Never kills by name."""
    if proc.poll() is not None:
        return
    if WINDOWS:
        subprocess.run(
            ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
            check=False,
            capture_output=True,
        )
    else:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            return
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
