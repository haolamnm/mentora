#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
echo "Building documentation in: $DIR"

uv run --with reportlab python "$DIR/scripts/md2pdf.py"
echo "All PDFs generated successfully."
