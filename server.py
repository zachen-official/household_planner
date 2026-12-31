#!/usr/bin/env python3
"""Local family planner backend for zypi (static UI + iCal proxy + photos)."""

from __future__ import annotations

import csv
import io
import json
import mimetypes
import os
import re
from datetime import date, datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import quote, unquote
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from icalendar import Calendar

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
CONFIG_PATH = Path(os.environ.get("PLANNER_CONFIG", ROOT / "config.json"))
HOST = os.environ.get("PLANNER_HOST", "127.0.0.1")
PORT = int(os.environ.get("PLANNER_PORT", "8080"))

_events_cache: tuple[float, str, int, list[dict[str, Any]]] | None = None
EVENTS_CACHE_TTL = 120
_grocery_cache: tuple[float, str, dict[str, Any]] | None = None
GROCERY_CACHE_TTL = 120
_GROCERY_DONE = frozenset({"x", "✓", "done", "yes", "1", "true", "checked"})
_GROCERY_BOOL_HEADERS = frozenset(
    {"bought", "done", "checked", "got", "check", "complete", "purchased"}
)
GROCERY_FORMAT_ERROR = "calendar format is not recognized"


class GroceryFormatError(Exception):
    """Raised when the Google Sheet layout is not Item + checkbox."""


def clear_events_cache() -> None:
    global _events_cache
    _events_cache = None


def clear_grocery_cache() -> None:
    global _grocery_cache
    _grocery_cache = None


def load_config() -> dict[str, Any]:
    if not CONFIG_PATH.is_file():
        example = ROOT / "config.example.json"
        raise FileNotFoundError(
            f"Missing {CONFIG_PATH}. Copy {example} to config.json and edit."
        )
    with CONFIG_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def tz(config: dict[str, Any]) -> ZoneInfo:
    return ZoneInfo(config.get("timezone") or "UTC")


def normalize_ical_url(url: str) -> str:
    url = url.strip()
    if url.startswith("webcal://"):
        return "https://" + url[len("webcal://") :]
    if url.startswith("http://"):
        return "https://" + url[len("http://") :]
    return url


def fetch_ics(url: str, timeout: int = 25) -> Calendar:
    url = normalize_ical_url(url)
    req = Request(url, headers={"User-Agent": "zypi-family-planner/1.0"})
    with urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    return Calendar.from_ical(raw)


def event_instances(
    cal: Calendar, zone: ZoneInfo, start: datetime, end: datetime
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for component in cal.walk():
        if component.name != "VEVENT":
            continue
        dtstart = component.decoded("dtstart")
        if dtstart is None:
            continue
        summary = str(component.get("summary") or "Event")
        loc = str(component.get("location") or "")

        if hasattr(dtstart, "dt"):
            dt = dtstart.dt
        else:
            dt = dtstart

        if isinstance(dt, date) and not isinstance(dt, datetime):
            start_dt = datetime.combine(dt, datetime.min.time(), tzinfo=zone)
            all_day = True
        else:
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=zone)
            start_dt = dt.astimezone(zone)
            all_day = False

        dur = None
        if component.get("duration"):
            try:
                dur = component.decoded("duration")
            except (KeyError, ValueError, TypeError):
                dur = None
        if dur:
            end_dt = start_dt + dur
        else:
            dtend = component.decoded("dtend") if component.get("dtend") else None
            if dtend and hasattr(dtend, "dt"):
                end_dt = dtend.dt
                if isinstance(end_dt, date) and not isinstance(end_dt, datetime):
                    end_dt = datetime.combine(end_dt, datetime.min.time(), tzinfo=zone)
                elif end_dt.tzinfo is None:
                    end_dt = end_dt.replace(tzinfo=zone)
                else:
                    end_dt = end_dt.astimezone(zone)
            else:
                end_dt = start_dt + timedelta(hours=1 if not all_day else 24)

        if end_dt < start or start_dt > end:
            continue

        out.append(
            {
                "title": summary,
                "location": loc,
                "start": start_dt.isoformat(),
                "end": end_dt.isoformat() if isinstance(end_dt, datetime) else start_dt.isoformat(),
                "allDay": all_day,
            }
        )
    return out


def calendar_feeds(config: dict[str, Any]) -> list[tuple[str, str]]:
    feeds: list[tuple[str, str]] = []
    for entry in config.get("calendars") or []:
        if not isinstance(entry, dict):
            continue
        url = str(entry.get("url") or "").strip()
        name = str(entry.get("name") or "Calendar")
        if url and "REPLACE" not in url and "YOUR_CALENDAR" not in url:
            feeds.append((name, url))
    for url in config.get("icalUrls") or []:
        url = str(url or "").strip()
        if url and "YOUR_CALENDAR" not in url and "REPLACE" not in url:
            feeds.append(("Calendar", url))
    return feeds


def collect_events(config: dict[str, Any], days: int = 7) -> list[dict[str, Any]]:
    global _events_cache
    now_mono = datetime.now(timezone.utc).timestamp()
    feeds = calendar_feeds(config)
    feed_key = json.dumps(feeds, sort_keys=True)
    if (
        _events_cache
        and now_mono - _events_cache[0] < EVENTS_CACHE_TTL
        and _events_cache[1] == feed_key
        and _events_cache[2] == days
    ):
        return _events_cache[3]

    zone = tz(config)
    now = datetime.now(zone)
    horizon = now + timedelta(days=days)
    merged: list[dict[str, Any]] = []
    if not feeds:
        merged.append(
            {
                "title": "Add Google Calendar iCal URL (see scripts/GOOGLE_CALENDAR.md)",
                "location": "",
                "start": now.isoformat(),
                "end": (now + timedelta(minutes=1)).isoformat(),
                "allDay": False,
                "hint": True,
            }
        )
    for name, url in feeds:
        try:
            cal = fetch_ics(url)
            for ev in event_instances(cal, zone, now - timedelta(days=1), horizon):
                ev["calendar"] = name
                merged.append(ev)
        except Exception as exc:  # noqa: BLE001 — show per-feed errors in UI
            merged.append(
                {
                    "title": f"{name}: calendar error",
                    "location": str(exc)[:120],
                    "start": now.isoformat(),
                    "end": (now + timedelta(minutes=1)).isoformat(),
                    "allDay": False,
                    "error": True,
                    "calendar": name,
                }
            )
    merged.sort(key=lambda e: e["start"])
    _events_cache = (now_mono, feed_key, days, merged)
    return merged


def list_photos(config: dict[str, Any]) -> list[str]:
    photo_dir = config.get("photoDirectory") or ""
    if not photo_dir:
        return []
    base = Path(photo_dir).expanduser()
    if not base.is_dir():
        return []
    exts = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
    files = sorted(
        (p for p in base.rglob("*") if p.is_file() and p.suffix.lower() in exts),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )[:50]
    urls: list[str] = []
    for p in files:
        rel = p.relative_to(base).as_posix()
        urls.append(f"/photos/{quote(rel, safe='/')}")
    return urls


def normalize_grocery_sheet_url(url: str) -> str:
    url = url.strip()
    if not url:
        return ""
    if "export?format=csv" in url or "output=csv" in url:
        return url
    match = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", url)
    if not match:
        return url
    sheet_id = match.group(1)
    gid_match = re.search(r"[#&?]gid=(\d+)", url)
    gid = gid_match.group(1) if gid_match else "0"
    return (
        f"https://docs.google.com/spreadsheets/d/{sheet_id}/export"
        f"?format=csv&gid={gid}"
    )


def fetch_text(url: str, timeout: int = 25) -> str:
    req = Request(url, headers={"User-Agent": "zypi-family-planner/1.0"})
    with urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8-sig")


def _boolish_cell(value: str) -> bool | None:
    raw = value.strip().lower()
    if not raw:
        return None
    if raw in ("false", "no", "0", "unchecked"):
        return False
    if raw in _GROCERY_DONE:
        return True
    return None


def parse_grocery_csv(text: str) -> list[dict[str, Any]]:
    rows = list(csv.reader(io.StringIO(text)))
    item_col: int | None = None
    check_col: int | None = None
    header_idx: int | None = None

    for idx, row in enumerate(rows):
        ic = cc = None
        for col, cell in enumerate(row):
            label = cell.strip().lower()
            if label == "item":
                ic = col
            if label in _GROCERY_BOOL_HEADERS:
                cc = col
        if ic is not None and cc is not None:
            item_col, check_col, header_idx = ic, cc, idx
            break

    if header_idx is None or item_col is None or check_col is None:
        raise GroceryFormatError(GROCERY_FORMAT_ERROR)

    items: list[dict[str, Any]] = []
    saw_checkbox_data = False

    for row in rows[header_idx + 1 :]:
        needed = max(item_col, check_col) + 1
        if len(row) < needed:
            row = [*row, *([""] * (needed - len(row)))]
        name = row[item_col].strip()
        check_cell = row[check_col].strip()
        parsed_bool = _boolish_cell(check_cell)

        if parsed_bool is not None or check_cell == "":
            if name or check_cell:
                saw_checkbox_data = True
        elif check_cell:
            raise GroceryFormatError(GROCERY_FORMAT_ERROR)

        if not name:
            continue

        items.append({"name": name, "checked": parsed_bool is True})

    if not items and not saw_checkbox_data and len(rows) > header_idx + 1:
        raise GroceryFormatError(GROCERY_FORMAT_ERROR)

    return items


def collect_groceries(config: dict[str, Any]) -> dict[str, Any]:
    global _grocery_cache
    raw_url = str(config.get("grocerySheetUrl") or "").strip()
    if not raw_url:
        return {"items": [], "configured": False}

    export_url = normalize_grocery_sheet_url(raw_url)
    now_mono = datetime.now(timezone.utc).timestamp()
    if (
        _grocery_cache
        and now_mono - _grocery_cache[0] < GROCERY_CACHE_TTL
        and _grocery_cache[1] == export_url
    ):
        return _grocery_cache[2]

    try:
        text = fetch_text(export_url)
        items = parse_grocery_csv(text)
        payload: dict[str, Any] = {"items": items, "configured": True, "error": None}
    except GroceryFormatError:
        payload = {
            "items": [],
            "configured": True,
            "error": GROCERY_FORMAT_ERROR,
        }
    except Exception as exc:  # noqa: BLE001
        payload = {
            "items": [],
            "configured": True,
            "error": str(exc)[:200],
        }

    if payload.get("items"):
        _grocery_cache = (now_mono, export_url, payload)
    else:
        clear_grocery_cache()
    return payload


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        pass

    def _send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, data: bytes, content_type: str) -> None:
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        try:
            config = load_config()
        except FileNotFoundError as exc:
            self._send_json({"error": str(exc)}, 503)
            return

        if path == "/api/config":
            legacy = config.get("refreshSeconds", 300)
            public = {
                "timezone": config.get("timezone"),
                "locationName": config.get("locationName"),
                "temperatureUnit": config.get("temperatureUnit", "fahrenheit"),
                "latitude": config.get("latitude"),
                "longitude": config.get("longitude"),
                "maxEvents": config.get("maxEvents", 8),
                "showPhotos": config.get("showPhotos", True),
                "eventsRefreshSeconds": config.get(
                    "eventsRefreshSeconds", legacy
                ),
                "weatherRefreshSeconds": config.get(
                    "weatherRefreshSeconds", 900
                ),
                "photoRotationSeconds": config.get("photoRotationSeconds", 45),
                "showGroceries": bool(str(config.get("grocerySheetUrl") or "").strip()),
                "groceryRefreshSeconds": config.get("groceryRefreshSeconds", 300),
            }
            self._send_json(public)
            return

        if path == "/api/events":
            days = 120
            m = re.search(r"[?&]days=(\d+)", self.path)
            if m:
                days = min(365, max(1, int(m.group(1))))
            if re.search(r"[?&]refresh=1(?:&|$)", self.path):
                clear_events_cache()
            self._send_json({"events": collect_events(config, days)})
            return

        if path == "/api/photos":
            self._send_json({"photos": list_photos(config)})
            return

        if path == "/api/groceries":
            if re.search(r"[?&]refresh=1(?:&|$)", self.path):
                clear_grocery_cache()
            self._send_json(collect_groceries(config))
            return

        if path.startswith("/photos/"):
            rel = unquote(path[len("/photos/") :]).lstrip("/")
            if ".." in Path(rel).parts:
                self.send_error(403)
                return
            photo_dir = Path(str(config.get("photoDirectory") or "")).expanduser()
            file_path = (photo_dir / rel).resolve()
            root = photo_dir.resolve()
            if not str(file_path).startswith(str(root)):
                self.send_error(403)
                return
            if not file_path.is_file():
                self.send_error(404)
                return
            mime, _ = mimetypes.guess_type(str(file_path))
            self._send_bytes(file_path.read_bytes(), mime or "application/octet-stream")
            return

        rel = path if path != "/" else "/index.html"
        file_path = (WEB / rel.lstrip("/")).resolve()
        if not str(file_path).startswith(str(WEB.resolve())) or not file_path.is_file():
            self.send_error(404)
            return
        mime, _ = mimetypes.guess_type(str(file_path))
        self._send_bytes(file_path.read_bytes(), mime or "text/plain")

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self.end_headers()


def main() -> None:
    print(f"Family planner on http://{HOST}:{PORT}/")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()