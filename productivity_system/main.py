#!/usr/bin/env python3
"""Productivity Management System - single entry point.

Interactive menu :  python main.py
Command line     :  python main.py add|list|search|update|complete|delete|report|seed ...
"""
import argparse
import sys

from productivity import analysis as an
from productivity import charts, seed
from productivity import models as m
from productivity.manager import TaskManager, TaskNotFound, format_table
from productivity.storage import StorageError

DATA = "data/tasks.csv"
CHARTS = "outputs/charts"


def run_report(path=DATA):
    df = an.load_dataframe(path)
    mt, _ = an.compute_metrics(df)
    print("\n=== PRODUCTIVITY SUMMARY ===")
    for k, v in mt.items():
        print(f"{k.replace('_', ' ').title():<28}: {v}")
    print("\n--- Category summary ---\n", an.category_summary(df).to_string())
    print("\n--- Priority summary ---\n", an.priority_summary(df).to_string())
    print("\n--- Weekly trend (last 6 weeks) ---\n", an.weekly_trend(df).tail(6).to_string())
    print("\n=== INSIGHTS ===")
    for i, line in enumerate(an.generate_insights(df), 1):
        print(f"{i}. {line}")
    files = charts.make_all(df, CHARTS)
    print("\nCharts saved:")
    for f in files:
        print("  ", f)


def ask(prompt, default=None):
    v = input(f"{prompt}{f' [{default}]' if default else ''}: ").strip()
    return v or default


def menu(mgr):
    options = """
 1 Add task        4 Delete task      7 Productivity report
 2 List tasks      5 Update task      8 Load sample data
 3 Search tasks    6 Complete task    0 Exit"""
    while True:
        print(options)
        choice = input("Choose: ").strip()
        try:
            if choice == "1":
                t = mgr.add(input("Title: "), input(f"Category {m.CATEGORIES}: "), input("Due date (YYYY-MM-DD): "),
                            ask("Priority (blank = auto)") , ask("Description", ""), ask("Estimated hours", "0"))
                print(f"Added task #{t['task_id']} with priority {t['priority']}.")
            elif choice == "2":
                print(format_table(mgr.sorted_view()))
            elif choice == "3":
                res = mgr.search(ask("Keyword", ""), ask("Category", None), ask("Status", None), ask("Priority", None))
                print(format_table(mgr.sorted_view(res)))
            elif choice == "4":
                t = mgr.delete(input("Task id: ")); print(f"Deleted '{t['title']}'.")
            elif choice == "5":
                mgr.update(input("Task id: "), input("Field: ").strip(), input("New value: ")); print("Updated.")
            elif choice == "6":
                mgr.complete(input("Task id: "), ask("Actual hours", None)); print("Marked completed.")
            elif choice == "7":
                run_report()
            elif choice == "8":
                if input("This overwrites current data. Type YES to confirm: ") == "YES":
                    seed.generate(DATA); mgr.tasks = TaskManager(DATA).tasks; print("Sample data loaded.")
            elif choice == "0":
                print("Goodbye."); return
            else:
                print("Invalid option. Enter a number from 0 to 8.")
        except (m.ValidationError, TaskNotFound, StorageError, an.AnalysisError) as e:
            print(f"Error: {e.args[0] if isinstance(e, KeyError) else e}")
        except (EOFError, KeyboardInterrupt):
            print("\nInput closed. Exiting."); return


def build_parser():
    p = argparse.ArgumentParser(description="Productivity Management System")
    p.add_argument("--data", default=DATA)
    sub = p.add_subparsers(dest="cmd")
    a = sub.add_parser("add"); a.add_argument("title"); a.add_argument("category"); a.add_argument("due")
    a.add_argument("--priority"); a.add_argument("--desc", default=""); a.add_argument("--hours", default="0")
    l = sub.add_parser("list"); l.add_argument("--all", action="store_true")
    s = sub.add_parser("search"); s.add_argument("keyword", nargs="?", default="")
    s.add_argument("--category"); s.add_argument("--status"); s.add_argument("--priority")
    u = sub.add_parser("update"); u.add_argument("id"); u.add_argument("field"); u.add_argument("value")
    c = sub.add_parser("complete"); c.add_argument("id"); c.add_argument("--hours")
    d = sub.add_parser("delete"); d.add_argument("id")
    sub.add_parser("report"); sub.add_parser("seed")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.cmd == "seed":
            seed.generate(args.data); print(f"Sample data written to {args.data}"); return 0
        if args.cmd == "report":
            run_report(args.data); return 0
        mgr = TaskManager(args.data)
        if args.cmd is None:
            menu(mgr)
        elif args.cmd == "add":
            t = mgr.add(args.title, args.category, args.due, args.priority, args.desc, args.hours)
            print(f"Added task #{t['task_id']} (priority {t['priority']}).")
        elif args.cmd == "list":
            view = mgr.sorted_view()
            print(format_table(view if args.all else [t for t in view if t["status"] != "Completed"]))
        elif args.cmd == "search":
            print(format_table(mgr.sorted_view(mgr.search(args.keyword, args.category, args.status, args.priority))))
        elif args.cmd == "update":
            mgr.update(args.id, args.field, args.value); print("Updated.")
        elif args.cmd == "complete":
            mgr.complete(args.id, args.hours); print("Marked completed.")
        elif args.cmd == "delete":
            print(f"Deleted '{mgr.delete(args.id)['title']}'.")
        return 0
    except (m.ValidationError, TaskNotFound, StorageError, an.AnalysisError) as e:
        print(f"Error: {e.args[0] if isinstance(e, KeyError) else e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
