#!/usr/bin/env bash
# S4-50 / SCRUM-52 entry point: build PA4-Group09.zip with the audited Python packager.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec python3 "$ROOT/scripts/package_pa4.py" "$@"
