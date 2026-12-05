"""Productivity analysis with Pandas (Phase 3)."""
import pandas as pd
from .storage import load_tasks
from . import models as m


class AnalysisError(Exception):
    pass


def load_dataframe(path):
    tasks = load_tasks(path)
    if not tasks:
        raise AnalysisError("No tasks available to analyse. Add tasks or run: python main.py seed")
    df = pd.DataFrame(tasks, columns=m.FIELDS)
    for c in ("created_date", "due_date", "completed_date"):
        df[c] = pd.to_datetime(df[c].replace("", pd.NA), errors="coerce")
    return df


def compute_metrics(df, today=None):
    today = pd.Timestamp(today or pd.Timestamp.today().normalize())
    done = df[df["status"] == "Completed"].copy()
    total = len(df)
    mt = {"total_tasks": total, "completed": len(done),
          "in_progress": int((df["status"] == "In Progress").sum()),
          "pending": int((df["status"] == "Pending").sum()),
          "completion_rate_pct": round(100 * len(done) / total, 1) if total else 0.0}

    if len(done):
        done["days_to_finish"] = (done["completed_date"] - done["created_date"]).dt.days
        done["late_days"] = (done["completed_date"] - done["due_date"]).dt.days
        mt["on_time_rate_pct"] = round(100 * (done["late_days"] <= 0).mean(), 1)
        mt["avg_days_to_finish"] = round(done["days_to_finish"].mean(), 2)
        timed = done[(done["estimated_hours"] > 0) & (done["actual_hours"] > 0)]
        mt["estimate_accuracy_ratio"] = (round(timed["actual_hours"].sum() / timed["estimated_hours"].sum(), 2)
                                         if len(timed) else None)
        mt["total_hours_logged"] = round(done["actual_hours"].sum(), 1)
    else:
        mt.update(on_time_rate_pct=0.0, avg_days_to_finish=0.0, estimate_accuracy_ratio=None,
                  total_hours_logged=0.0)

    open_t = df[df["status"] != "Completed"]
    mt["overdue_open"] = int((open_t["due_date"] < today).sum())
    return mt, done


def weekly_trend(df):
    created = df.set_index("created_date").resample("W-SUN").size().rename("created")
    comp = (df.dropna(subset=["completed_date"]).set_index("completed_date")
              .resample("W-SUN").size().rename("completed"))
    out = pd.concat([created, comp], axis=1).fillna(0).astype(int)
    out["completion_ratio_pct"] = (100 * out["completed"] / out["created"].where(out["created"] > 0)).round(1)
    return out


def category_summary(df):
    g = df.groupby("category").agg(total=("task_id", "count"),
                                   completed=("status", lambda s: (s == "Completed").sum()),
                                   hours=("actual_hours", "sum"))
    g["completion_rate_pct"] = (100 * g["completed"] / g["total"]).round(1)
    return g.sort_values("completion_rate_pct", ascending=False)


def priority_summary(df):
    g = df.groupby("priority").agg(total=("task_id", "count"),
                                   completed=("status", lambda s: (s == "Completed").sum()))
    g["completion_rate_pct"] = (100 * g["completed"] / g["total"]).round(1)
    return g.reindex([p for p in reversed(m.PRIORITIES) if p in g.index])


def weekday_summary(done):
    order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    return done["completed_date"].dt.day_name().value_counts().reindex(order, fill_value=0)


def generate_insights(df, today=None):
    mt, done = compute_metrics(df, today)
    ins = [f"Overall completion rate is {mt['completion_rate_pct']}% ({mt['completed']} of {mt['total_tasks']} tasks)."]
    if mt["completed"]:
        cat = category_summary(df)
        ins.append(f"Strongest category: {cat.index[0]} ({cat.iloc[0]['completion_rate_pct']}% done). "
                   f"Weakest: {cat.index[-1]} ({cat.iloc[-1]['completion_rate_pct']}%).")
        wd = weekday_summary(done)
        ins.append(f"Most productive day: {wd.idxmax()} ({wd.max()} tasks completed).")
        ins.append(f"{mt['on_time_rate_pct']}% of completed tasks were finished on or before their due date.")
        r = mt["estimate_accuracy_ratio"]
        if r:
            verdict = "underestimated" if r > 1.05 else "overestimated" if r < 0.95 else "estimated well"
            ins.append(f"Time estimates: actual/estimated = {r}, so effort is generally {verdict}.")
        wk = weekly_trend(df)
        if len(wk) >= 4:
            recent, prior = wk["completed"].tail(2).mean(), wk["completed"].iloc[-4:-2].mean()
            trend = "rising" if recent > prior else "falling" if recent < prior else "flat"
            ins.append(f"Recent weekly output is {trend} ({recent:.1f}/week vs {prior:.1f}/week before).")
    if mt["overdue_open"]:
        ins.append(f"{mt['overdue_open']} open task(s) are overdue and need attention.")
    return ins
