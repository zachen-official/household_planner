# Photos on the family planner

The slideshow reads **image files from disk** on zypi (not iCloud/Google directly). Anything in the folder can rotate on the display.

## 1. Folder on zypi

Default (in `config.json`):

```text
/home/zachen/Pictures/planner
```

Supported: `.jpg`, `.jpeg`, `.png`, `.webp`, `.gif` (up to 50 newest files; UI rotates 12).

```bash
ssh zypi.local 'mkdir -p ~/Pictures/planner'
```

## 2. One-time copy from your Mac

From your Mac (folder with family photos):

```bash
scp -r ~/Pictures/FamilyAlbum/* zypi.local:~/Pictures/planner/
```

Or use the script:

```bash
bash ~/Desktop/family-planner/scripts/sync-photos.sh ~/Pictures/FamilyAlbum
```

## 3. Keep syncing (recommended)

**Option A — run rsync when you add photos** (same `sync-photos.sh` script; safe to re-run).

**Option B — [Syncthing](https://syncthing.net/)**  
Install on Mac + Pi, share a folder → `~/Pictures/planner`. New phone photos appear automatically if you sync a camera-roll folder.

**Option C — Google Photos / iCloud**  
No simple secret URL like calendars. Typical approach:

- **Google:** [rclone](https://rclone.org) on the Pi to a Google Photos album (advanced), or export/download on Mac → rsync.
- **iCloud:** enable iCloud Drive on Mac, put album in a folder, point `sync-photos.sh` at that path.

## 4. Config knobs

`~/family-planner/config.json`:

```json
"showPhotos": true,
"photoDirectory": "/home/zachen/Pictures/planner",
"photoRotationSeconds": 45
```

Set `"showPhotos": false` to hide the panel.

## 5. Check

```bash
ssh zypi.local 'ls ~/Pictures/planner | head; curl -s http://127.0.0.1:8080/api/photos'
```

Refresh the kiosk browser after adding files (no restart required).