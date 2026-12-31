# Google Photos → family planner (monthly on Mac)

**Flow:** Google Photos → **rclone** → `~/Pictures/PlannerPhotos` → **SSH/rsync** → zypi `~/Pictures/planner`

Light on the **Pi** (files only). All Google auth happens on your **Mac**.

## 1. Install rclone (Mac)

```bash
# Apple Silicon / Intel universal (pick one):
brew install rclone
# or:
# curl -O https://downloads.rclone.org/rclone-current-osx-arm64.zip && unzip ... && sudo mv rclone /usr/local/bin/
```

## 2. Google Cloud OAuth (one time)

1. [Google Cloud Console](https://console.cloud.google.com/) → create a project (e.g. `family-planner`).
2. **APIs & Services → Enable APIs** → enable **Google Photos Library API**.
3. **OAuth consent screen** → External → add your Gmail as test user.
4. **Credentials → Create credentials → OAuth client ID → Desktop app**.
5. Download JSON (optional; rclone can guide you).

## 3. Configure rclone

```bash
rclone config
```

- **n** new remote  
- Name: **`gphotos`** (or set `PLANNER_RCLONE_REMOTE`)  
- Storage: **Google Photos** (number varies by rclone version)  
- Follow browser login with your Google account (`you@gmail.com`)  
- Scope: **Read-only** is enough  

Test:

```bash
rclone lsf gphotos:album
```

## 4. Choose what to sync

**Option A — Album (recommended)**  
In [Google Photos](https://photos.google.com/) create album **`Family Planner`**. Add photos you want on the wall (or share with partner).

```bash
rclone copy "gphotos:album/Family Planner" ~/Pictures/PlannerPhotos --update
```

**Option B — Recent months (automatic)**  
Set `PLANNER_GPHOTOS_MODE=months` — pulls **this month + last month** into subfolders.

## 5. Monthly job (already installed if you ran `install-macos-monthly-photos.sh`)

Runs **1st of month, 4:00 AM**. Uses Google Photos by default.

**Test manually:**

```bash
bash ~/Desktop/family-planner/scripts/monthly-planner-photos.sh
tail -50 ~/Library/Logs/planner-photo-sync.log
```

**Customize** (edit `~/Library/LaunchAgents/com.zackchen.planner-photo-sync.plist` → add `EnvironmentVariables`):

| Key | Example |
|-----|---------|
| `PLANNER_RCLONE_REMOTE` | `gphotos` |
| `PLANNER_GPHOTOS_ALBUM` | `Family Planner` |
| `PLANNER_GPHOTOS_MODE` | `album` or `months` |
| `PLANNER_PHOTO_DIR` | `~/Pictures/PlannerPhotos` |
| `PLANNER_PI_HOST` | `zypi.local` |

Then: `launchctl bootout gui/$(id -u) ~/Library/LaunchAgents/com.zackchen.planner-photo-sync.plist && launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.zackchen.planner-photo-sync.plist`

## 6. Pi checklist

```bash
ssh zypi.local 'mkdir -p ~/Pictures/planner && curl -s http://127.0.0.1:8080/api/photos'
```

Mac must be on **home Wi‑Fi** and awake (or run the script by hand after the 1st).

## Notes

- Google **API** projects in testing mode may need token refresh occasionally; re-run `rclone config reconnect gphotos:` if downloads stop.
- Videos are skipped on the slideshow (images only). Add `--gphotos-media-filter` in the script if you need filters.
- First download can be large; monthly runs use `--update` for incremental copies.