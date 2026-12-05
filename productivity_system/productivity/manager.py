"""Task management: add, update, delete, search, display (Phase 2)."""
from datetime import date
from . import models as m
from .storage import load_tasks, save_tasks


class TaskNotFound(KeyError):
    pass


class TaskManager:
    def __init__(self, path="data/tasks.csv"):
        self.path = path
        self.tasks = load_tasks(path)

    def _next_id(self):
        return max((t["task_id"] for t in self.tasks), default=0) + 1

    def _get(self, task_id):
        try:
            tid = int(task_id)
        except (TypeError, ValueError):
            raise m.ValidationError(f"task id must be a whole number, got '{task_id}'.")
        for t in self.tasks:
            if t["task_id"] == tid:
                return t
        raise TaskNotFound(f"No task with id {tid}.")

    def add(self, title, category, due_date, priority=None, description="",
            estimated_hours=0, today=None):
        task = m.build_task(self._next_id(), title, category, due_date, priority,
                            description, estimated_hours, today)
        self.tasks.append(task)
        save_tasks(self.path, self.tasks)
        return task

    def update(self, task_id, field, value, today=None):
        task = self._get(task_id)
        task[field] = m.validate_update(task, field, value)
        if field == "status":
            stamp = (today or date.today()).strftime(m.DATE_FMT)
            task["completed_date"] = stamp if task["status"] == "Completed" else ""
        save_tasks(self.path, self.tasks)
        return task

    def complete(self, task_id, actual_hours=None, today=None):
        task = self._get(task_id)
        hours = m.validate_hours(actual_hours, "actual_hours") if actual_hours is not None else None
        task = self.update(task_id, "status", "Completed", today)
        if hours is not None:
            task["actual_hours"] = hours
            save_tasks(self.path, self.tasks)
        return task

    def delete(self, task_id):
        task = self._get(task_id)
        self.tasks.remove(task)
        save_tasks(self.path, self.tasks)
        return task

    def search(self, keyword="", category=None, status=None, priority=None):
        res = self.tasks
        if keyword:
            k = keyword.lower()
            res = [t for t in res if k in t["title"].lower() or k in t["description"].lower()]
        if category:
            c = m._choice(category, m.CATEGORIES, "category")
            res = [t for t in res if t["category"] == c]
        if status:
            s = m._choice(status, m.STATUSES, "status")
            res = [t for t in res if t["status"] == s]
        if priority:
            p = m._choice(priority, m.PRIORITIES, "priority")
            res = [t for t in res if t["priority"] == p]
        return res

    def sorted_view(self, tasks=None):
        """Open tasks first, then priority (high->low), then due date."""
        tasks = self.tasks if tasks is None else tasks
        return sorted(tasks, key=lambda t: (t["status"] == "Completed",
                                            -m.PRIORITY_RANK[t["priority"]], t["due_date"]))


def format_table(tasks):
    if not tasks:
        return "(no tasks found)"
    head = f"{'ID':>3}  {'Title':<32} {'Category':<9} {'Priority':<8} {'Status':<11} {'Due':<10}"
    lines = [head, "-" * len(head)]
    for t in tasks:
        title = t["title"] if len(t["title"]) <= 31 else t["title"][:28] + "..."
        lines.append(f"{t['task_id']:>3}  {title:<32} {t['category']:<9} {t['priority']:<8} "
                     f"{t['status']:<11} {t['due_date']:<10}")
    return "\n".join(lines)
