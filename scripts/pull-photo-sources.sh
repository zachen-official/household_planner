#!/bin/bash
# Best-effort: fill ~/Pictures/PlannerPhotos from Downloads, Google Photos, iCloud.
# Always exits 0 so Pi sync can run from local folder even when cloud steps fail.

set -uo pipefail

export PATH="${HOME}/bin:${HOME}/.local/bin:/opt/homebrew/bin:/usr/local/bin:${PATH}"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LOCAL_DIR="${PLANNER_PHOTO_DIR:-$HOME/Pictures/PlannerPhotos}"
RCLONE_REMOTE="${PLANNER_RCLONE_REMOTE:-gphotos}"
GPHOTOS_ALBUM="${PLANNER_GPHOTOS_ALBUM:-Family Planner}"
GPHOTOS_MODE="${PLANNER_GPHOTOS_MODE:-album}"
ICLOUD_DIR="${PLANNER_ICLOUD_DIR:-}"

mkdir -p "$LOCAL_DIR"

echo "── Downloads (AirDrop) ──"
bash "$SCRIPT_DIR/import-downloads-photos.sh" "$LOCAL_DIR" || echo "Downloads import failed (continuing)"

echo "── Google Photos ──"
if command -v rclone >/dev/null 2>&1 && rclone listremotes 2>/dev/null | grep -q "^${RCLONE_REMOTE}:"; then
  if [[ "$GPHOTOS_MODE" == "months" ]]; then
    this_month="$(date +%Y-%m)"
    last_month="$(date -v-1m +%Y-%m 2>/dev/null || date -d 'last month' +%Y-%m)"
    err=0
    for ym in "$this_month" "$last_month"; do
      rclone copy "${RCLONE_REMOTE}:media/by-month/${ym}" "${LOCAL_DIR}/${ym}" \
        --update --transfers 2 --checkers 4 --timeout 5m || err=1
    done
    [[ "$err" -eq 0 ]] && echo "Google Photos OK" || echo "Google Photos failed (continuing)"
  else
    if rclone copy "${RCLONE_REMOTE}:album/${GPHOTOS_ALBUM}" "$LOCAL_DIR" \
      --update --transfers 2 --checkers 4 --timeout 10m; then
      echo "Google Photos OK"
    else
      echo "Google Photos failed (continuing)"
    fi
  fi
else
  echo "Google Photos skipped (rclone remote ${RCLONE_REMOTE} not configured)"
fi

echo "── iCloud / local album folder ──"
if [[ -n "$ICLOUD_DIR" && -d "$ICLOUD_DIR" ]]; then
  mkdir -p "${LOCAL_DIR}/icloud"
  if rsync -a --update \
    --include='*/' \
    --include='*.jpg' --include='*.JPG' \
    --include='*.jpeg' --include='*.JPEG' \
    --include='*.png' --include='*.PNG' \
    --include='*.webp' --include='*.gif' \
    --include='*.heic' --include='*.HEIC' \
    --exclude='*' \
    "${ICLOUD_DIR}/" "${LOCAL_DIR}/icloud/"; then
    echo "iCloud folder OK"
  else
    echo "iCloud folder sync failed (continuing)"
  fi
else
  echo "iCloud skipped (set PLANNER_ICLOUD_DIR to a synced Photos folder on Mac)"
fi

exit 0