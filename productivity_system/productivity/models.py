"""Task schema, category/priority rules and input validation (Phase 1 + 2)."""
from datetime import date, datetime

FIELDS = ["task_id", "title", "description", "category", "priority", "status",
          "created_date", "due_date", "completed_date", "estimated_hours", "actual_hours"]

CATEGORIES = ["Study", "Work", "Personal", "Health", "Finance", "Other"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]
PRIORITY_RANK = {p: i for i, p in enumerate(PRIORITIES, start=1)}
STATUSES = ["Pending", "In Progress", "Completed"]
DATE_FMT = "%Y-%m-%d"
MAX_TITLE = 100
MAX_HOURS = 100.0


class ValidationError(ValueError):
    """Raised when user input breaks a field rule."""


def parse_date(value, field="date"):
    try:
        return datetime.strptime(str(value).strip(), DATE_FMT).date()
    except ValueError:
        raise ValidationError(f"{field} must be a real date in YYYY-MM-DD format, got '{value}'.")


def _choice(value, options, field):
    v = str(value).strip().lower()
    for o in options:
        if o.lower() == v:
            return o
    raise ValidationError(f"{field} must be one of {options}, got '{value}'.")


def validate_title(title):
    t = str(title).strip()
    if not t:
        raise ValidationError("title cannot be empty.")
    if len(t) > MAX_TITLE:
        raise ValidationError(f"title cannot exceed {MAX_TITLE} characters.")
    return t


def validate_hours(value, field):
    if value in ("", None):
        return 0.0
    try:
        h = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field} must be a number, got '{value}'.")
    if not 0 <= h <= MAX_HOURS:
        raise ValidationError(f"{field} must be between 0 and {MAX_HOURS}, got {h}.")
    return round(h, 2)


def suggest_priority(due, today=None):
    """Priority rule: derived from days remaining until the due date."""
    days = (due - (today or date.today())).days
    if days <= 1:
        return "Critical"
    if days <= 3:
        return "High"
    if days <= 7:
        return "Medium"
    return "Low"


def build_task(task_id, title, category, due_date, priority=None, description="",
               estimated_hours=0, today=None):
    """Validate raw input and return a clean task dict."""
    today = today or date.today()
    due = parse_date(due_date, "due_date")
    if due < today:
        raise ValidationError("due_date cannot be in the past for a new task.")
    return {
        "task_id": int(task_id),
        "title": validate_title(title),
        "description": str(description).strip()[:300],
        "category": _choice(category, CATEGORIES, "category"),
        "priority": _choice(priority, PRIORITIES, "priority") if priority else suggest_priority(due, today),
        "status": "Pending",
        "created_date": today.strftime(DATE_FMT),
        "due_date": due.strftime(DATE_FMT),
        "completed_date": "",
        "estimated_hours": validate_hours(estimated_hours, "estimated_hours"),
        "actual_hours": 0.0,
    }


def validate_update(task, field, value):
    """Return the cleaned value for updating one field of an existing task."""
    if field == "title":
        return validate_title(value)
    if field == "description":
        return str(value).strip()[:300]
    if field == "category":
        return _choice(value, CATEGORIES, "category")
    if field == "priority":
        return _choice(value, PRIORITIES, "priority")
    if field == "status":
        return _choice(value, STATUSES, "status")
    if field == "due_date":
        d = parse_date(value, "due_date")
        if d < parse_date(task["created_date"], "created_date"):
            raise ValidationError("due_date cannot be before the created_date.")
        return d.strftime(DATE_FMT)
    if field in ("estimated_hours", "actual_hours"):
        return validate_hours(value, field)
    raise ValidationError(f"Field '{field}' cannot be updated. Allowed: title, description, category, "
                          "priority, status, due_date, estimated_hours, actual_hours.")
