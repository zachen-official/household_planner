#!/bin/bash
set -euo pipefail
UNIT="$HOME/.config/systemd/user/family-planner.service"
mkdir -p "$HOME/.config/systemd/user"
cat > "$UNIT" <<EOF
[Unit]
Description=Family planner web app
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=$HOME/family-planner
ExecStart=$HOME/family-planner/.venv/bin/python server.py
Restart=on-failure
Environment=PLANNER_HOST=127.0.0.1
Environment=PLANNER_PORT=8080

[Install]
WantedBy=default.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now family-planner.service
loginctl enable-linger "$(whoami)" 2>/dev/null || true
systemctl --user status family-planner.service --no-pager