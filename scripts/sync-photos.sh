#!/bin/bash
# Push the newest images from ~/Pictures/PlannerPhotos to the Pi slideshow folder.
# Usage: bash sync-photos.sh [local_folder] [host]
# Env: PLANNER_SYNC_MAX_PHOTOS (default 50, matches planner server)

set -euo pipefail

SRC="${1:-$HOME/Pictures/PlannerPhotos}"
DEST_HOST="${2:-zypi.local}"
REMOTE_DIR="Pictures/planner"
MAX="${PLANNER_SYNC_MAX_PHOTOS:-50}"
STAGING="$SRC/.sync-latest"

if [[ ! -d "$SRC" ]]; then
  echo "Source folder not found: $SRC"
  echo "Create it or pass a path: bash $0 /path/to/photos"
  exit 1
fi

export SRC STAGING MAX
python3 <<'PY'
import os
import shutil
from pathlib import Path

src = Path(os.environ["SRC"]).expanduser().resolve()
staging = Path(os.environ["STAGING"]).resolve()
max_photos = int(os.environ["MAX"])
exts = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

if staging.exists():
    shutil.rmtree(staging)
staging.mkdir(parents=True)

files: list[Path] = []
for p in src.rglob("*"):
    if not p.is_file():
        continue
    if ".sync-latest" in p.parts:
        continue
    if p.suffix.lower() not in exts:
        continue
    files.append(p)

files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
picked = files[:max_photos]

for p in picked:
    rel = p.relative_to(src)
    dest = staging / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, dest)

print(f"Latest {len(picked)} image(s) from {src} (of {len(files)} total)")
PY

count="$(find "$STAGING" -type f 2>/dev/null | wc -l | tr -d ' ')"
if [[ "${count:-0}" -eq 0 ]]; then
  echo "No images under $SRC — nothing to push to Pi"
  exit 0
fi

echo "Syncing $STAGING → $DEST_HOST:~/$REMOTE_DIR/ ($count files)"
ssh "$DEST_HOST" "mkdir -p ~/$REMOTE_DIR"
rsync -av --delete \
  --include='*/' \
  --include='*.jpg' --include='*.JPG' \
  --include='*.jpeg' --include='*.JPEG' \
  --include='*.png' --include='*.PNG' \
  --include='*.webp' --include='*.gif' \
  --exclude='*' \
  "$STAGING/" "$DEST_HOST:~/$REMOTE_DIR/"

echo "Done. $count image(s) on Pi (newest under $SRC)."