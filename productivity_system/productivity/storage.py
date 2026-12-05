"""CSV persistence with atomic writes and corruption handling."""
import csv
import os
import tempfile
from .models import FIELDS


class StorageError(Exception):
    pass


def load_tasks(path):
    """Return list of task dicts. Missing file -> []; bad file -> StorageError."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if reader.fieldnames is None:
                return []
            missing = set(FIELDS) - set(reader.fieldnames)
            if missing:
                raise StorageError(f"CSV is missing required columns: {sorted(missing)}")
            rows = []
            for r in reader:
                r["task_id"] = int(r["task_id"])
                r["estimated_hours"] = float(r["estimated_hours"] or 0)
                r["actual_hours"] = float(r["actual_hours"] or 0)
                rows.append({k: r[k] for k in FIELDS})
            return rows
    except (ValueError, KeyError, TypeError) as e:
        raise StorageError(f"Corrupted data in '{path}': {e}") from e
    except PermissionError as e:
        raise StorageError(f"No permission to read '{path}'.") from e


def save_tasks(path, tasks):
    """Write atomically (temp file + rename) so a crash never leaves a half-written CSV."""
    folder = os.path.dirname(os.path.abspath(path))
    tmp = None
    try:
        os.makedirs(folder, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(tasks)
        os.replace(tmp, path)
    except OSError as e:
        if tmp and os.path.exists(tmp):
            os.remove(tmp)
        raise StorageError(f"Could not save to '{path}': {e}") from e
