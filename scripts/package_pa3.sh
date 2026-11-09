#!/usr/bin/env bash
# Package the documentation-only PA3 submission.
# .git is intentionally excluded; git_log.txt carries the complete history.
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST_DIR="$ROOT_DIR/dist"
PKG_NAME="PA3-Group09"
TARGET_DIR="$DIST_DIR/$PKG_NAME"
ZIP_FILE="$DIST_DIR/$PKG_NAME.zip"
SIZE_LIMIT=20971520

required_tools=(git rsync zip unzip find sort awk stat)
for tool in "${required_tools[@]}"; do
  command -v "$tool" >/dev/null || { echo "ERROR: missing tool: $tool" >&2; exit 1; }
done

rm -rf "$TARGET_DIR" "$ZIP_FILE"
mkdir -p "$TARGET_DIR"

copy_required() {
  local source="$1"
  local destination="$TARGET_DIR/$2"
  test -f "$ROOT_DIR/$source" || { echo "ERROR: missing required artifact: $source" >&2; exit 1; }
  mkdir -p "$(dirname "$destination")"
  cp "$ROOT_DIR/$source" "$destination"
}

copy_required README.md README.md
copy_required Changes.md Changes.md
copy_required Changes.pdf Changes.pdf
if [ -f "$ROOT_DIR/.env.example" ]; then cp "$ROOT_DIR/.env.example" "$TARGET_DIR/.env.example"; fi

git -C "$ROOT_DIR" log --all --graph --decorate --date=iso \
  --pretty=format:'%h - %an (%ad): %s' > "$TARGET_DIR/git_log.txt"

rsync -a --delete \
  --exclude='.git/' --exclude='node_modules/' --exclude='.next/' --exclude='out/' \
  --exclude='build/' --exclude='dist/' --exclude='venv/' --exclude='.venv/' \
  --exclude='__pycache__/' --exclude='.pytest_cache/' --exclude='.env' \
  --exclude='.DS_Store' "$ROOT_DIR/src/" "$TARGET_DIR/src/"

rsync -a --delete \
  --exclude='pa1/' --exclude='pa2/' --exclude='pa3/' --exclude='pa4/' --exclude='pa5/' \
  --exclude='.git/' --exclude='node_modules/' --exclude='.next/' --exclude='out/' \
  --exclude='build/' --exclude='dist/' --exclude='venv/' --exclude='.venv/' \
  --exclude='__pycache__/' --exclude='.pytest_cache/' --exclude='.env' \
  --exclude='.DS_Store' "$ROOT_DIR/docs/" "$TARGET_DIR/docs/"

rsync -a --delete --exclude='node_modules/' --exclude='.next/' --exclude='out/' \
  --exclude='build/' --exclude='dist/' --exclude='.env' --exclude='.DS_Store' \
  "$ROOT_DIR/ui-prototype/" "$TARGET_DIR/ui-prototype/"
rsync -a --delete --exclude='dist/' --exclude='.DS_Store' \
  "$ROOT_DIR/scripts/" "$TARGET_DIR/scripts/"

copy_required docs/management/project_plan.md docs/management/project_plan.md
copy_required docs/management/project_plan.pdf docs/management/project_plan.pdf
copy_required docs/requirements/vision_document.md docs/requirements/vision_document.md
copy_required docs/requirements/vision_document.pdf docs/requirements/vision_document.pdf
copy_required docs/requirements/use_cases.md docs/requirements/use_cases.md
copy_required docs/requirements/use_cases.pdf docs/requirements/use_cases.pdf
copy_required docs/management/weekly_reports.md docs/management/weekly_reports.md
copy_required docs/management/weekly_reports.pdf docs/management/weekly_reports.pdf
copy_required docs/management/ai_usage_appendix.md docs/management/ai_usage_appendix.md
copy_required docs/management/ai_usage_appendix.pdf docs/management/ai_usage_appendix.pdf
copy_required docs/assets/jira-sprint3.png docs/assets/jira-sprint3.png

cd "$DIST_DIR"
zip -r -9 -q "$ZIP_FILE" "$PKG_NAME" -x '*/.DS_Store' '*/__MACOSX/*'

archive_bytes=$(stat -c '%s' "$ZIP_FILE")
if (( archive_bytes >= SIZE_LIMIT )); then
  echo "ERROR: archive is ${archive_bytes} bytes; limit is ${SIZE_LIMIT} bytes" >&2
  find "$TARGET_DIR" -type f -printf '%s\t%p\n' | sort -nr | head -10 >&2
  exit 1
fi

unzip -tq "$ZIP_FILE"
if unzip -Z1 "$ZIP_FILE" | awk '/(^|\/)(node_modules|\.next|out|build|dist|venv|\.venv|__pycache__|\.pytest_cache|\.git)(\/|$)/ { print; found=1 } END { exit !found }'; then
  echo "ERROR: excluded directory found in archive" >&2
  unzip -Z1 "$ZIP_FILE" >&2
  exit 1
fi

echo "Created $ZIP_FILE (${archive_bytes} bytes)"
