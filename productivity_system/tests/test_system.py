"""Phase 4: valid, invalid and boundary tests. Run: python -m unittest -v"""
import os, tempfile, unittest
from datetime import date
from productivity import models as m, analysis as an
from productivity.manager import TaskManager, TaskNotFound
from productivity.storage import load_tasks, save_tasks, StorageError

TODAY = date(2026, 12, 5)


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "t.csv")
        self.mgr = TaskManager(self.path)

    def tearDown(self):
        self.dir.cleanup()

    def add(self, title="Task", due="2026-12-20", **kw):
        return self.mgr.add(title, kw.pop("category", "Study"), due, today=TODAY, **kw)


class TestValid(Base):
    def test_add_persists_to_csv(self):
        self.add("Write report", priority="high", estimated_hours="2.5")
        again = TaskManager(self.path)
        self.assertEqual(again.tasks[0]["title"], "Write report")
        self.assertEqual(again.tasks[0]["priority"], "High")

    def test_ids_increment_and_not_reused_after_delete(self):
        a, b = self.add("A"), self.add("B")
        self.mgr.delete(b["task_id"])
        self.assertEqual(self.add("C")["task_id"], a["task_id"] + 1)

    def test_update_and_complete_sets_date(self):
        t = self.add()
        self.mgr.complete(t["task_id"], 1.5, today=TODAY)
        got = self.mgr.tasks[0]
        self.assertEqual((got["status"], got["completed_date"], got["actual_hours"]), ("Completed", "2026-12-05", 1.5))

    def test_reopen_clears_completed_date(self):
        t = self.add(); self.mgr.complete(t["task_id"], today=TODAY)
        self.mgr.update(t["task_id"], "status", "pending")
        self.assertEqual(self.mgr.tasks[0]["completed_date"], "")

    def test_search_filters(self):
        self.add("Python lab"); self.add("Gym", category="Health")
        self.assertEqual(len(self.mgr.search("python")), 1)
        self.assertEqual(len(self.mgr.search(category="health")), 1)
        self.assertEqual(self.mgr.search("nothing"), [])

    def test_delete(self):
        t = self.add(); self.mgr.delete(t["task_id"])
        self.assertEqual(TaskManager(self.path).tasks, [])

    def test_sorted_view_open_high_priority_first(self):
        self.add("low", priority="Low"); self.add("crit", priority="Critical")
        self.assertEqual(self.mgr.sorted_view()[0]["title"], "crit")


class TestPriorityRule(unittest.TestCase):
    def test_boundaries(self):
        d = lambda n: date.fromordinal(TODAY.toordinal() + n)
        cases = {0: "Critical", 1: "Critical", 2: "High", 3: "High", 4: "Medium", 7: "Medium", 8: "Low"}
        for days, want in cases.items():
            self.assertEqual(m.suggest_priority(d(days), TODAY), want, f"{days} days")


class TestInvalid(Base):
    def test_empty_title(self):
        for bad in ("", "   "):
            with self.assertRaises(m.ValidationError): self.add(bad)

    def test_bad_category_priority(self):
        with self.assertRaises(m.ValidationError): self.add(category="Gaming")
        with self.assertRaises(m.ValidationError): self.add(priority="Urgent")

    def test_bad_dates(self):
        for bad in ("2026-13-01", "2026-02-30", "05/12/2026", "tomorrow", ""):
            with self.assertRaises(m.ValidationError, msg=bad): self.add(due=bad)

    def test_past_due_rejected(self):
        with self.assertRaises(m.ValidationError): self.add(due="2026-12-04")

    def test_bad_hours(self):
        for bad in ("abc", "-1", "100.1"):
            with self.assertRaises(m.ValidationError, msg=bad): self.add(estimated_hours=bad)

    def test_unknown_id_and_non_numeric_id(self):
        with self.assertRaises(TaskNotFound): self.mgr.delete(99)
        with self.assertRaises(m.ValidationError): self.mgr.update("x", "title", "n")

    def test_update_bad_field_or_value(self):
        t = self.add()
        with self.assertRaises(m.ValidationError): self.mgr.update(t["task_id"], "task_id", 5)
        with self.assertRaises(m.ValidationError): self.mgr.update(t["task_id"], "status", "Done!")
        with self.assertRaises(m.ValidationError): self.mgr.update(t["task_id"], "due_date", "2026-01-01")

    def test_failed_complete_does_not_change_task(self):
        t = self.add()
        with self.assertRaises(m.ValidationError): self.mgr.complete(t["task_id"], "oops")
        self.assertEqual(self.mgr.tasks[0]["status"], "Pending")


class TestBoundary(Base):
    def test_title_length_limit(self):
        self.add("x" * 100)
        with self.assertRaises(m.ValidationError): self.add("x" * 101)

    def test_due_today_allowed(self):
        self.assertEqual(self.add(due="2026-12-05")["priority"], "Critical")

    def test_hours_limits(self):
        self.add(estimated_hours="0"); self.add(estimated_hours="100")

    def test_leap_day(self):
        self.mgr.add("leap", "Other", "2028-02-29", today=TODAY)

    def test_commas_quotes_unicode_survive_csv(self):
        self.add('Buy "milk", eggs, café ☕')
        self.assertEqual(TaskManager(self.path).tasks[0]["title"], 'Buy "milk", eggs, café ☕')


class TestStorage(Base):
    def test_missing_file_is_empty(self):
        self.assertEqual(load_tasks(os.path.join(self.dir.name, "none.csv")), [])

    def test_missing_columns(self):
        with open(self.path, "w") as f: f.write("a,b\n1,2\n")
        with self.assertRaises(StorageError): load_tasks(self.path)

    def test_corrupt_number(self):
        self.add()
        with open(self.path) as f: text = f.read().replace("\n1,", "\nONE,", 1)
        with open(self.path, "w") as f: f.write(text)
        with self.assertRaises(StorageError): load_tasks(self.path)

    def test_empty_file(self):
        open(self.path, "w").close(); self.assertEqual(load_tasks(self.path), [])

    def test_unwritable_location(self):
        blocker = os.path.join(self.dir.name, "blocker")
        with open(blocker, "w") as f:
            f.write("x")
        with self.assertRaises(StorageError):
            save_tasks(os.path.join(blocker, "x.csv"), [])

    def test_no_temp_files_left(self):
        self.add(); self.assertEqual([f for f in os.listdir(self.dir.name) if f.endswith(".tmp")], [])


class TestAnalysis(Base):
    def test_empty_data_raises(self):
        with self.assertRaises(an.AnalysisError): an.load_dataframe(self.path)

    def test_metrics_on_known_data(self):
        a, b = self.add("a", due="2026-12-10"), self.add("b", due="2026-12-10")
        self.mgr.complete(a["task_id"], 2, today=TODAY)
        mt, _ = an.compute_metrics(an.load_dataframe(self.path), TODAY)
        self.assertEqual((mt["total_tasks"], mt["completed"], mt["completion_rate_pct"]), (2, 1, 50.0))
        self.assertEqual(mt["on_time_rate_pct"], 100.0)

    def test_no_completed_tasks_does_not_crash(self):
        self.add()
        df = an.load_dataframe(self.path)
        self.assertTrue(an.generate_insights(df, TODAY))


if __name__ == "__main__":
    unittest.main()
