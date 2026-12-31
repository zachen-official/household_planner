#!/bin/bash
# Stage recent photos from ~/Downloads (e.g. AirDrop) into the planner sync folder.
# HEIC/HEIF are converted to JPEG for the Pi slideshow.
#
# Usage: bash import-downloads-photos.sh [dest_folder]
# Env:
#   PLANNER_PHOTO_DIR     — planner staging root (default ~/Pictures/PlannerPhotos)
#   PLANNER_DOWNLOADS_DIR — source (default ~/Downloads)
#   PLANNER_DOWNLOADS_MAX_AGE_DAYS — only files touched in last N days (default 120)

set -euo pipefail

LOCAL_DIR="${1:-${PLANNER_PHOTO_DIR:-$HOME/Pictures/PlannerPhotos}}"
DOWNLOADS="${PLANNER_DOWNLOADS_DIR:-$HOME/Downloads}"
MAX_AGE_DAYS="${PLANNER_DOWNLOADS_MAX_AGE_DAYS:-120}"
DEST="$LOCAL_DIR/airdrop"

mkdir -p "$DEST"

if [[ ! -d "$DOWNLOADS" ]]; then
  echo "Downloads folder not found: $DOWNLOADS"
  exit 0
fi

now_epoch="$(date +%s)"
max_age_sec=$((MAX_AGE_DAYS * 86400))

imported=0
skipped=0

list_file="$(mktemp "${TMPDIR:-/tmp}/planner-dl.XXXXXX")"
trap 'rm -f "$list_file"' EXIT

find "$DOWNLOADS" -maxdepth 1 -type f \
  \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' \
    -o -iname '*.webp' -o -iname '*.gif' \
    -o -iname '*.heic' -o -iname '*.heif' \) \
  -print0 >"$list_file"

while IFS= read -r -d '' src; do
  base="$(basename "$src")"
  stem="${base%.*}"
  ext="${base##*.}"
  ext_lower="$(printf '%s' "$ext" | tr '[:upper:]' '[:lower:]')"

  mtime="$(stat -f '%m' "$src")"
  if (( now_epoch - mtime > max_age_sec )); then
    skipped=$((skipped + 1))
    continue
  fi

  case "$ext_lower" in
    jpg|jpeg|png|webp|gif)
      out="$DEST/$base"
      if [[ -f "$out" ]] && [[ "$(stat -f '%m' "$out")" -ge "$mtime" ]]; then
        skipped=$((skipped + 1))
        continue
      fi
      cp -p "$src" "$out"
      imported=$((imported + 1))
      ;;
    heic|heif)
      out="$DEST/${stem}.jpg"
      if [[ -f "$out" ]] && [[ "$(stat -f '%m' "$out")" -ge "$mtime" ]]; then
        skipped=$((skipped + 1))
        continue
      fi
      if sips -s format jpeg "$src" --out "$out" >/dev/null 2>&1; then
        touch -r "$src" "$out" 2>/dev/null || true
        imported=$((imported + 1))
      else
        echo "Skip (HEIC convert failed): $src"
        skipped=$((skipped + 1))
      fi
      ;;
    *)
      skipped=$((skipped + 1))
      ;;
  esac
done <"$list_file"

echo "Downloads → $DEST: imported $imported, skipped $skipped (max age ${MAX_AGE_DAYS}d)"