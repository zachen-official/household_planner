# Monthly photo sync (Mac → zypi)

Put photos in **`~/Pictures/PlannerPhotos`** (copy/paste or any way you like). The Pi gets the **newest 50** images from that folder (`PLANNER_SYNC_MAX_PHOTOS`).

**Quick sync:** `bash ~/Desktop/family-planner/scripts/sync-planner-photos-now.sh`

**Schedule:** 1st of each month, 4:00 AM  
**Log:** `~/Library/Logs/planner-photo-sync.log`  
**Install:** `bash ~/Desktop/family-planner/scripts/install-macos-monthly-photos.sh`