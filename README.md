# Family Planner (self-hosted DAKboard-style board)

Runs on **zypi**: clock, weather (Open-Meteo), calendar(s) via **secret iCal URLs**, optional local photo slideshow.

## 1. Google / Apple calendar iCal link

- **Google:** Calendar → Settings → your calendar → **Secret address in iCal format**
- **Apple iCloud:** Calendar → Share → **Public Calendar** or private link → `.ics` URL

Paste URL(s) into `config.json` → `icalUrls`.

## 2. Configure

```bash
cp config.example.json config.json
# edit timezone, lat/lon, icalUrls, photoDirectory
```

## 3. Deploy to zypi

```bash
rsync -av --exclude '__pycache__' --exclude '.venv' --exclude 'config.json' \
  ~/Desktop/family-planner/ zypi.local:~/family-planner/
```

On the Pi (once):

```bash
cd ~/family-planner
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
mkdir -p ~/Pictures/planner
cp config.example.json config.json   # if not copied
nano config.json
```

## 4. Run at boot (systemd user service)

```bash
mkdir -p ~/.config/systemd/user
# see deploy/install-service.sh on Pi after sync
systemctl --user enable --now family-planner.service
loginctl enable-linger zachen
```

## 5. Point kiosk at local app

In `~/.config/planner-url` on the Pi:

```
http://127.0.0.1:8080/
```

Reboot or restart kiosk script.

## Dev on Mac

```bash
cd ~/Desktop/family-planner
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
cp config.example.json config.json
python server.py
# open http://127.0.0.1:8080
```