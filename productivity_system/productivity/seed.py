"""Generate reproducible sample records (about 10 weeks of history)."""
import random
from datetime import date, timedelta
from . import models as m
from .storage import save_tasks

TITLES = {
    "Study": ["Revise calculus notes", "Python lab assignment", "Read research paper", "Mock test practice",
              "Prepare seminar slides", "Finish DBMS project"],
    "Work": ["Client status report", "Code review", "Update project plan", "Team meeting prep",
             "Fix login bug", "Write documentation"],
    "Personal": ["Book train tickets", "Clean workspace", "Call family", "Plan weekend trip", "Renew passport"],
    "Health": ["Morning run", "Gym session", "Doctor appointment", "Meal prep", "Yoga class"],
    "Finance": ["Pay electricity bill", "Update expense sheet", "File tax documents", "Review budget"],
    "Other": ["Organise photos", "Reply to emails", "Backup laptop"],
}
# completion probability reflects realistic habits: health/work better than finance/other
P_DONE = {"Study": 0.80, "Work": 0.88, "Personal": 0.65, "Health": 0.75, "Finance": 0.55, "Other": 0.45}


def generate(path, n=64, today=None, seed=42):
    rnd = random.Random(seed)
    today = today or date.today()
    start = today - timedelta(days=70)
    tasks = []
    for i in range(1, n + 1):
        cat = rnd.choices(m.CATEGORIES, weights=[26, 24, 14, 16, 10, 10])[0]
        created = start + timedelta(days=rnd.randint(0, 68))
        due = created + timedelta(days=rnd.randint(1, 10))
        est = round(rnd.choice([0.5, 1, 1.5, 2, 3, 4, 6]), 1)
        t = {"task_id": i, "title": rnd.choice(TITLES[cat]), "description": f"Sample {cat.lower()} task",
             "category": cat, "priority": m.suggest_priority(due, created), "status": "Pending",
             "created_date": created.strftime(m.DATE_FMT), "due_date": due.strftime(m.DATE_FMT),
             "completed_date": "", "estimated_hours": est, "actual_hours": 0.0}
        if rnd.random() < P_DONE[cat] and created < today:
            # work tends to cluster on weekdays; late finishers slip 1-4 days
            slip = rnd.choices([-2, -1, 0, 1, 2, 4], weights=[10, 20, 25, 20, 15, 10])[0]
            done = min(max(created, due + timedelta(days=slip)), today)
            t.update(status="Completed", completed_date=done.strftime(m.DATE_FMT),
                     actual_hours=round(max(0.25, est * rnd.uniform(0.6, 1.6)), 2))
        elif rnd.random() < 0.3:
            t["status"] = "In Progress"
        tasks.append(t)
    save_tasks(path, tasks)
    return tasks
