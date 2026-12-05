# Phase 1 - Design and Plan

## Problem
Individuals lose track of tasks and cannot see *how* they work. The system lets a user record tasks,
tracks their lifecycle, and turns the history into measurable productivity insights.

## Task flow
`Add (validate, auto-priority) -> Pending -> In Progress -> Completed (date stamped, hours logged)`
Any task can be searched, updated or deleted. Every change is saved to CSV immediately.
Analysis reads the same CSV, so the management and analytics parts are one pipeline.

```
 User -> main.py (menu/CLI) -> manager.py -> models.py (validation) -> storage.py -> data/tasks.csv
                                                                                         |
                                  outputs/charts <- charts.py <- analysis.py (Pandas) <--+
```

## Data fields
| Field | Type | Rule |
|---|---|---|
| task_id | int | auto-increment, next id = highest existing id + 1 |
| title | text | required, 1-100 chars |
| description | text | optional, max 300 chars |
| category | choice | Study, Work, Personal, Health, Finance, Other |
| priority | choice | Low, Medium, High, Critical |
| status | choice | Pending, In Progress, Completed |
| created_date, due_date, completed_date | YYYY-MM-DD | real calendar dates; new due date cannot be in the past; completed date auto-set |
| estimated_hours, actual_hours | float | 0 to 100 |

## Priority rule (when the user does not choose one)
Days until due: 0-1 -> Critical, 2-3 -> High, 4-7 -> Medium, 8+ -> Low.
Lists are sorted: open tasks first, then priority high to low, then earliest due date.

## Category logic
Six fixed categories keep data comparable for analysis; unknown categories are rejected rather than silently created.

## Storage method
CSV (human readable, opens in Excel, loads directly into Pandas). Writes go to a temp file then
`os.replace`, so a crash cannot leave a half-written file.

## Expected outputs
Task tables in the terminal; a text summary (completion rate, on-time rate, average days to finish,
estimate accuracy, overdue count); written insights; five PNG charts.
