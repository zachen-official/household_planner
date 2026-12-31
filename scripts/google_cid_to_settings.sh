#!/bin/bash
# Print Google Calendar settings URL from a share link ?cid=... or raw base64 cid
cid="${1#*cid=}"
cid="${cid%%&*}"
python3 - "$cid" <<'PY'
import base64, sys
from urllib.parse import quote
cid = sys.argv[1].strip()
for pad in ("", "=", "==", "==="):
    try:
        cal_id = base64.b64decode(cid + pad).decode()
        break
    except Exception:
        cal_id = None
if not cal_id:
    print("Could not decode cid")
    sys.exit(1)
enc = quote(cal_id, safe="")
print("Calendar ID:", cal_id)
print("Settings:", f"https://calendar.google.com/calendar/u/0/r/settings/calendar/{enc}")
print("Public iCal (only if calendar is public):")
print(f"https://calendar.google.com/calendar/ical/{enc}/public/basic.ics")
PY