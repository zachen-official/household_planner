#!/bin/bash
# Install a LaunchAgent: run planner photo sync on the 1st of each month at 4:00 AM.
set -euo pipefail

LABEL="com.zackchen.planner-photo-sync"
SCRIPT="$HOME/Desktop/family-planner/scripts/monthly-planner-photos.sh"
PLIST="$HOME/Library/LaunchAgents/${LABEL}.plist"

if [[ ! -x "$SCRIPT" ]]; then
  SCRIPT="$(cd "$(dirname "$0")" && pwd)/monthly-planner-photos.sh"
  chmod +x "$SCRIPT" "$(dirname "$0")/sync-photos.sh"
fi

mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"

cat >"$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>${LABEL}</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>${SCRIPT}</string>
  </array>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Day</key>
    <integer>1</integer>
    <key>Hour</key>
    <integer>4</integer>
    <key>Minute</key>
    <integer>0</integer>
  </dict>
  <key>StandardOutPath</key>
  <string>${HOME}/Library/Logs/planner-photo-sync.log</string>
  <key>StandardErrorPath</key>
  <string>${HOME}/Library/Logs/planner-photo-sync.log</string>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PLANNER_RCLONE_REMOTE</key>
    <string>gphotos</string>
    <key>PLANNER_GPHOTOS_ALBUM</key>
    <string>Family Planner</string>
    <key>PLANNER_GPHOTOS_MODE</key>
    <string>album</string>
    <key>PATH</key>
    <string>${HOME}/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string>
  </dict>
</dict>
</plist>
EOF

launchctl bootout "gui/$(id -u)" "$PLIST" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
launchctl enable "gui/$(id -u)/${LABEL}"

echo "Installed: ${PLIST}"
echo "Runs: 1st of every month at 4:00 AM"
echo "Test now: bash ${SCRIPT}"
echo "Log: ${HOME}/Library/Logs/planner-photo-sync.log"