"""Chart generation with Matplotlib (Phase 3). Saves PNG files, never needs a display."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from . import analysis as an


def _save(fig, outdir, name):
    os.makedirs(outdir, exist_ok=True)
    p = os.path.join(outdir, name)
    fig.tight_layout()
    fig.savefig(p, dpi=130)
    plt.close(fig)
    return p


def make_all(df, outdir="outputs/charts", today=None):
    mt, done = an.compute_metrics(df, today)
    paths = []

    wk = an.weekly_trend(df)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(wk.index, wk["created"], marker="o", label="Created", color="#7a8aa0")
    ax.plot(wk.index, wk["completed"], marker="o", label="Completed", color="#1f77b4", linewidth=2.5)
    ax.fill_between(wk.index, wk["completed"], alpha=0.15, color="#1f77b4")
    ax.set(title="Weekly Task Completion Trend", xlabel="Week ending", ylabel="Number of tasks")
    ax.legend(); ax.grid(alpha=0.3); fig.autofmt_xdate()
    paths.append(_save(fig, outdir, "1_weekly_completion_trend.png"))

    cat = an.category_summary(df)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.bar(cat.index, cat["completion_rate_pct"], color="#2a9d8f")
    ax.bar_label(bars, fmt="%.0f%%", padding=3)
    ax.set(title="Completion Rate by Category", xlabel="Category", ylabel="Completion rate (%)", ylim=(0, 110))
    ax.grid(axis="y", alpha=0.3)
    paths.append(_save(fig, outdir, "2_category_completion_rate.png"))

    pr = an.priority_summary(df)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(pr.index, pr["completed"], label="Completed", color="#1f77b4")
    ax.bar(pr.index, pr["total"] - pr["completed"], bottom=pr["completed"], label="Not completed", color="#e9c46a")
    ax.set(title="Tasks by Priority and Outcome", xlabel="Priority", ylabel="Number of tasks")
    ax.legend(); ax.grid(axis="y", alpha=0.3)
    paths.append(_save(fig, outdir, "3_priority_breakdown.png"))

    wd = an.weekday_summary(done)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar([d[:3] for d in wd.index], wd.values, color="#e76f51")
    ax.set(title="Tasks Completed by Day of Week", xlabel="Day", ylabel="Tasks completed")
    ax.grid(axis="y", alpha=0.3)
    paths.append(_save(fig, outdir, "4_weekday_productivity.png"))

    t = done[(done["estimated_hours"] > 0) & (done["actual_hours"] > 0)]
    fig, ax = plt.subplots(figsize=(6, 5.5))
    ax.scatter(t["estimated_hours"], t["actual_hours"], alpha=0.7, color="#6a4c93")
    lim = max(t["estimated_hours"].max(), t["actual_hours"].max()) * 1.1 if len(t) else 1
    ax.plot([0, lim], [0, lim], "--", color="grey", label="Perfect estimate")
    ax.set(title="Estimated vs Actual Hours", xlabel="Estimated hours", ylabel="Actual hours")
    ax.legend(); ax.grid(alpha=0.3)
    paths.append(_save(fig, outdir, "5_estimate_vs_actual.png"))
    return paths
