#!/bin/bash
# Monthly: newest images in ~/Pictures/PlannerPhotos → zypi (local folder only).

set -euo pipefail

LOG="${HOME}/Library/Logs/planner-photo-sync.log"
LOCAL_DIR="${PLANNER_PHOTO_DIR:-$HOME/Pictures/PlannerPhotos}"
PI_HOST="${PLANNER_PI_HOST:-zypi.local}"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

mkdir -p "$LOCAL_DIR"
exec >>"$LOG" 2>&1
echo "======== $(date '+%Y-%m-%d %H:%M:%S') monthly photo sync ========"

echo "Syncing newest images from $LOCAL_DIR to Raspberry Pi ($PI_HOST)…"
bash "$SCRIPT_DIR/sync-photos.sh" "$LOCAL_DIR" "$PI_HOST"
echo "Finished OK"