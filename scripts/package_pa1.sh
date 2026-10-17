#!/usr/bin/env bash
# scripts/package_pa1.sh
# Packages PA1 deliverables according to course submission requirements:
# Output: dist/PA1-Group09.zip containing PA1-Group09/ directory

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST_DIR="$ROOT_DIR/dist"
PKG_NAME="PA1-Group09"
TARGET_DIR="$DIST_DIR/$PKG_NAME"
ZIP_FILE="$DIST_DIR/$PKG_NAME.zip"

echo "=========================================="
echo "Packaging Mentora Deliverables for PA1"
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

# 4. Copy src/ directory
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

# 7. Create ZIP archive
echo "Compressing into $ZIP_FILE..."
cd "$DIST_DIR"
# Remove any accidental .DS_Store files in the target tree first
find "$PKG_NAME" -name ".DS_Store" -delete 2>/dev/null || true
zip -r -q "$ZIP_FILE" "$PKG_NAME" -x "*.DS_Store" "*__MACOSX*"

echo "=========================================="
echo "Packaging complete!"
echo "File created: $ZIP_FILE"
echo "Archive size: $(du -h "$ZIP_FILE" | cut -f1)"
echo "=========================================="
