#!/bin/bash
# Push newest images from ~/Pictures/PlannerPhotos to zypi (local folder only).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LOCAL_DIR="${PLANNER_PHOTO_DIR:-$HOME/Pictures/PlannerPhotos}"
PI_HOST="${PLANNER_PI_HOST:-zypi.local}"

mkdir -p "$LOCAL_DIR"
bash "$SCRIPT_DIR/sync-photos.sh" "$LOCAL_DIR" "$PI_HOST"