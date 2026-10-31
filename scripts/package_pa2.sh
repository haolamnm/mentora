#!/usr/bin/env bash
# scripts/package_pa2.sh
# Packages PA2 deliverables according to course submission requirements:
# Output: dist/PA2-Group09.zip containing PA2-Group09/ directory
# Moodle Requirement: Max 20 MB per file, named PA2-Group09.zip

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST_DIR="$ROOT_DIR/dist"
PKG_NAME="PA2-Group09"
TARGET_DIR="$DIST_DIR/$PKG_NAME"
ZIP_FILE="$DIST_DIR/$PKG_NAME.zip"

echo "=========================================="
echo "Packaging Mentora Deliverables for PA2"
echo "Target: $ZIP_FILE"
echo "=========================================="

# 1. Clean previous packaging artifacts
rm -rf "$TARGET_DIR" "$ZIP_FILE"
mkdir -p "$TARGET_DIR"

# 2. Update and copy git commit log
echo "Exporting Git commit history..."
git -C "$ROOT_DIR" log --graph --pretty=format:'%h - %an (%ad): %s' --date=short > "$ROOT_DIR/git_log.txt"
cp "$ROOT_DIR/git_log.txt" "$ROOT_DIR/docs/management/git_log.txt"
cp "$ROOT_DIR/git_log.txt" "$TARGET_DIR/git_log.txt"

# 3. Copy root files
echo "Copying root files..."
cp "$ROOT_DIR/README.md" "$TARGET_DIR/"
if [ -f "$ROOT_DIR/.env.example" ]; then
  cp "$ROOT_DIR/.env.example" "$TARGET_DIR/"
fi

# 4. Copy src/ directory (including Spec Kit constitution and template memory)
echo "Copying src/..."
mkdir -p "$TARGET_DIR/src"
if [ -d "$ROOT_DIR/src" ]; then
  cp -R "$ROOT_DIR/src/"* "$TARGET_DIR/src/" 2>/dev/null || true
  cp -R "$ROOT_DIR/src/."* "$TARGET_DIR/src/" 2>/dev/null || true
fi

# 5. Copy docs/ directory
# Excluding course assignment handouts (pa1-pa5), temporary cache files, and OS metadata
echo "Copying docs/..."
mkdir -p "$TARGET_DIR/docs"
rsync -av \
  --exclude="pa1/" \
  --exclude="pa2/" \
  --exclude="pa3/" \
  --exclude="pa4/" \
  --exclude="pa5/" \
  --exclude=".DS_Store" \
  --exclude="*.tmp" \
  "$ROOT_DIR/docs/" "$TARGET_DIR/docs/"

# 6. Copy ui-prototype (excluding node_modules, .next, and OS files)
if [ -d "$ROOT_DIR/ui-prototype" ]; then
  echo "Copying ui-prototype/..."
  mkdir -p "$TARGET_DIR/ui-prototype"
  rsync -av \
    --exclude="node_modules/" \
    --exclude=".next/" \
    --exclude=".DS_Store" \
    "$ROOT_DIR/ui-prototype/" "$TARGET_DIR/ui-prototype/"
fi

# 7. Verification of mandatory PA2 deliverables inside package
echo "Verifying mandatory PA2 artifacts in package..."
test -f "$TARGET_DIR/docs/management/project_plan.md" || (echo "ERROR: project_plan.md missing" && exit 1)
test -f "$TARGET_DIR/docs/management/project_plan.pdf" || (echo "ERROR: project_plan.pdf missing" && exit 1)
test -f "$TARGET_DIR/docs/requirements/vision_document.md" || (echo "ERROR: vision_document.md missing" && exit 1)
test -f "$TARGET_DIR/docs/requirements/vision_document.pdf" || (echo "ERROR: vision_document.pdf missing" && exit 1)
test -f "$TARGET_DIR/src/constitution.md" || (echo "ERROR: src/constitution.md missing" && exit 1)
test -f "$TARGET_DIR/src/constitution.pdf" || (echo "ERROR: src/constitution.pdf missing" && exit 1)
test -f "$TARGET_DIR/docs/management/spec_kit_training.md" || (echo "ERROR: spec_kit_training.md missing" && exit 1)
test -f "$TARGET_DIR/docs/management/spec_kit_training.pdf" || (echo "ERROR: spec_kit_training.pdf missing" && exit 1)
test -f "$TARGET_DIR/docs/management/weekly_reports.md" || (echo "ERROR: weekly_reports.md missing" && exit 1)
test -f "$TARGET_DIR/docs/management/weekly_reports.pdf" || (echo "ERROR: weekly_reports.pdf missing" && exit 1)
test -f "$TARGET_DIR/docs/management/ai_usage_appendix.md" || (echo "ERROR: ai_usage_appendix.md missing" && exit 1)
test -f "$TARGET_DIR/docs/management/ai_usage_appendix.pdf" || (echo "ERROR: ai_usage_appendix.pdf missing" && exit 1)
test -f "$TARGET_DIR/docs/assets/jira-sprint2.png" || (echo "ERROR: jira-sprint2.png missing" && exit 1)
test -f "$TARGET_DIR/git_log.txt" || (echo "ERROR: git_log.txt missing" && exit 1)

echo "All mandatory PA2 artifacts successfully verified in package!"

# 8. Create ZIP archive
echo "Compressing into $ZIP_FILE..."
cd "$DIST_DIR"
find "$PKG_NAME" -name ".DS_Store" -delete 2>/dev/null || true
zip -r -q "$ZIP_FILE" "$PKG_NAME" -x "*.DS_Store" "*__MACOSX*"

ARCHIVE_SIZE_BYTES=$(wc -c < "$ZIP_FILE" | tr -d ' ')
ARCHIVE_SIZE_MB=$(( ARCHIVE_SIZE_BYTES / 1048576 ))

echo "=========================================="
echo "PA2 Packaging complete!"
echo "File created: $ZIP_FILE"
echo "Archive size: $(du -h "$ZIP_FILE" | cut -f1) (${ARCHIVE_SIZE_MB} MB)"
if [ "$ARCHIVE_SIZE_MB" -ge 20 ]; then
  echo "WARNING: Archive size exceeds 20 MB Moodle limit! (${ARCHIVE_SIZE_MB} MB)"
  exit 1
else
  echo "SUCCESS: Archive size is well within the 20 MB Moodle limit."
fi
echo "=========================================="
