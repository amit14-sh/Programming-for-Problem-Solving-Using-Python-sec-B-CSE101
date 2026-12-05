# Productivity Management System (Python Capstone)

**Name:** Amit Raturi | **Roll No:** 2601201026 | **Course:** Programming for Problem Solving Using Python (CSE101), Sec B

**GitHub repository:** https://github.com/amit14-sh/Programming-for-Problem-Solving-Using-Python-sec-B-CSE101/tree/main

One application for managing tasks, analysing productivity with Pandas, and producing charts.
Entry point: `main.py`. Storage: `data/tasks.csv`.

## Quick start
```bash
pip install -r requirements.txt     # pandas, matplotlib (Python 3.9+)
python main.py seed                 # load 64 sample records into data/tasks.csv
python main.py                      # interactive menu
python main.py report               # metrics + insights + 5 charts in outputs/charts/
python -m unittest discover -s tests -t . -v    # 30 tests
```

## Command-line usage
| Command | Example |
|---|---|
| add | `python main.py add "Finish lab" Study 2026-12-10 --hours 3 [--priority High] [--desc "..."]` |
| list | `python main.py list [--all]` (open tasks by default, sorted by priority then due date) |
| search | `python main.py search python --category study --status pending --priority high` |
| update | `python main.py update 5 due_date 2026-12-20` |
| complete | `python main.py complete 5 --hours 2.5` |
| delete | `python main.py delete 5` |
| report | `python main.py report` |

Use `--data path.csv` before the command to work on a different file.

## Project layout
```
main.py                  CLI + interactive menu (single entry point)
productivity/models.py   fields, categories, priority rule, validation
productivity/storage.py  CSV load/save (atomic write, corruption checks)
productivity/manager.py  add / update / complete / delete / search / display
productivity/analysis.py Pandas metrics, weekly trend, summaries, insights
productivity/charts.py   5 Matplotlib charts
productivity/seed.py     reproducible sample data generator
tests/test_system.py     valid, invalid, boundary, storage, analysis tests
data/                    tasks.csv (live), sample_tasks.csv (submitted sample)
docs/                    PLAN.md (Phase 1), REPORT.md (Phase 5)
outputs/charts/          generated PNG charts
outputs/traces/          test results, CLI demo, error demo, analysis report
screenshots/             10 screenshots of the running system
```
