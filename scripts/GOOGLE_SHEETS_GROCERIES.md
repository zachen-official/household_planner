# Groceries from Google Sheets

Uses **Item** + checkbox column (**Bought**, **Done**, **Checked**, etc.).

| Item   | Bought |
|--------|--------|
| Milk   | FALSE  |
| Eggs   | TRUE   |

**Share:** Anyone with the link → **Viewer**

**config.json:**

```json
"grocerySheetUrl": "https://docs.google.com/spreadsheets/d/…/edit?usp=sharing",
"groceryRefreshSeconds": 300
```

If the sheet layout changes, the display shows: **calendar format is not recognized**

Restart: `systemctl --user restart family-planner.service`