# Partiful (your **entire** account, not one party)

Partiful only gives **one private subscription URL per account**. It includes **all events** that match your sync rules—not the single event you opened.

You get that link **from** any event page, but the URL is the **whole Partiful feed**.

## Get the full-account link

**Desktop or mobile browser**

1. Open **any** Partiful event you're on (hosted, going, or invited).
2. Tap the **calendar** icon under the date/time.
3. Tap **Google Calendar** or **Copy link** / **Copy Link**.
4. That URL is your **personal Partiful calendar** — paste it on zypi once.

**App — what to include**

- Profile → **Settings** (gear) → **Calendar sync preferences** → **Manage synced calendar**
- Turn on hosted / going / invited / etc. so the **feed** contains everything you want on the wall display.

## Add on zypi (direct — updates every few minutes)

```bash
cd ~/family-planner
python3 scripts/set_calendar_url.py add 'PASTE_PARTIFUL_FEED_URL' 'Partiful'
systemctl --user restart family-planner
```

`webcal://…` is fine.

## Alternative: Partiful → Google → Pi

If you already subscribed in Google Calendar:

1. [calendar.google.com](https://calendar.google.com) → **⋮** on the **Partiful** calendar (under My calendars / Other calendars).
2. **Settings and sharing** → **Integrate calendar** → **Secret address in iCal format**.
3. Add that URL on zypi as `Partiful` (same as any Google calendar).

Google may refresh that subscription only ~**once per day**; **direct Partiful URL on the Pi** is usually fresher.

---

**Do not share** the Partiful feed URL — anyone with it can see your events.