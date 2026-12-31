#!/usr/bin/env python3
"""Manage iCal feeds in config.json.

  python3 set_calendar_url.py add 'https://...ics' 'Mom'
  python3 set_calendar_url.py list
  python3 set_calendar_url.py remove 'Mom'
  python3 set_calendar_url.py replace 'https://...ics' 'Primary'   # wipe others
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config.json"


def load() -> dict:
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def save(config: dict) -> None:
    config.setdefault("icalUrls", [])
    CONFIG.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")


def add(url: str, name: str) -> None:
    config = load()
    calendars = config.setdefault("calendars", [])
    for entry in calendars:
        if entry.get("url") == url or entry.get("name") == name:
            entry["name"] = name
            entry["url"] = url
            save(config)
            print(f"Updated: {name}")
            return
    calendars.append({"name": name, "url": url})
    save(config)
    print(f"Added: {name} ({len(calendars)} calendar(s) total)")


def replace(url: str, name: str) -> None:
    config = load()
    config["calendars"] = [{"name": name, "url": url}]
    save(config)
    print(f"Replaced all calendars with: {name}")


def remove(name: str) -> None:
    config = load()
    before = len(config.get("calendars") or [])
    config["calendars"] = [
        c for c in config.get("calendars") or [] if c.get("name") != name
    ]
    if len(config["calendars"]) == before:
        print(f"No calendar named {name!r}")
        sys.exit(1)
    save(config)
    print(f"Removed: {name}")


def list_calendars() -> None:
    config = load()
    for i, c in enumerate(config.get("calendars") or [], 1):
        url = str(c.get("url", ""))
        short = url[:50] + "…" if len(url) > 50 else url
        print(f"{i}. {c.get('name', '?')}: {short}")
    if not config.get("calendars"):
        print("(none — use: set_calendar_url.py add URL name)")


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    cmd = sys.argv[1].lower()
    if cmd == "list":
        list_calendars()
        return
    if cmd == "remove" and len(sys.argv) >= 3:
        remove(sys.argv[2])
        return
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    url = sys.argv[-2].strip() if cmd in ("add", "replace") else sys.argv[1].strip()
    name = sys.argv[-1].strip()
    if cmd == "replace":
        replace(url, name)
    elif cmd == "add":
        if not url.startswith(("http", "webcal://")):
            print("URL must start with https:// or webcal://")
            sys.exit(1)
        add(url, name)
    elif url.startswith(("http", "webcal://")):
        # legacy: set_calendar_url.py 'url' 'name' → add, not replace
        add(url, name if len(sys.argv) > 2 else "Google Calendar")
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()