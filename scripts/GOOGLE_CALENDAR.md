# Google Calendar(s) on the family planner

Each Google calendar has **its own** iCal link. Add as many as you want; events merge on the board.

## Get the link (every calendar)

1. [calendar.google.com](https://calendar.google.com) on a **computer**.
2. Left sidebar — find the calendar under **My calendars** (or calendars you’ve added).
3. **⋮** next to that calendar → **Settings and sharing**.
4. Scroll to **Integrate calendar** → copy **Secret address in iCal format** (click the **eye** if hidden).

Repeat for **each** calendar you want on the wall display.

## Your calendars vs shared

| Calendar type | Shows in sidebar? | iCal link? |
|---------------|-------------------|------------|
| Your primary (`you@gmail.com`) | My calendars | Yes — secret iCal |
| Calendar you **created** (e.g. Family) | My calendars | Yes |
| Someone **shared** with you (subscribed) | Often My calendars | Usually yes, if you open **⋮ → Settings and sharing** for **that** calendar |
| **Birthdays** / **Holidays** / read-only holiday feeds | Various | Often **no** secret iCal — skip or use a real events calendar |
| You only see **free/busy** for a shared cal | Yes, but limited | iCal may show blocks without titles — ask owner for “See all event details” |

**Best for a family board:** one shared **Family** calendar everyone edits, plus optional personal calendars (each with its own iCal URL on the Pi).

## Add calendars on zypi

```bash
cd ~/family-planner
python3 scripts/set_calendar_url.py add 'https://calendar.google.com/calendar/ical/...' 'Zack'
python3 scripts/set_calendar_url.py add 'https://calendar.google.com/calendar/ical/...' 'Partner'
python3 scripts/set_calendar_url.py add 'https://calendar.google.com/calendar/ical/...' 'Family'
python3 scripts/set_calendar_url.py list
systemctl --user restart family-planner
```

Remove one: `python3 scripts/set_calendar_url.py remove 'Partner'`

Replace all with one: `python3 scripts/set_calendar_url.py replace 'URL' 'Only cal'`

## Manual edit

`~/family-planner/config.json`:

```json
"calendars": [
  { "name": "Zack", "url": "https://calendar.google.com/calendar/ical/.../basic.ics" },
  { "name": "Family", "url": "https://calendar.google.com/calendar/ical/.../basic.ics" }
]
```

The UI shows the **calendar name** under each event.