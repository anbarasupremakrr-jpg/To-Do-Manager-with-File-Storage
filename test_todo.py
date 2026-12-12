import json
import os
import tempfile
import unittest
from io import StringIO
from unittest.mock import patch

import todo

HERE = os.path.dirname(os.path.abspath(__file__))


class TodoTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "tasks.json")

    def tearDown(self):
        self.dir.cleanup()

    def sample(self):
        with open(os.path.join(HERE, "sample_tasks.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_list_order_matches_test_plan(self):
        ids = [t["id"] for t in todo.sorted_for_list(self.sample())]
        self.assertEqual(ids, [4, 6, 1, 3, 2, 5])

    def test_missing_file_gives_empty_list(self):
        self.assertEqual(todo.load_tasks(self.path), [])

    def test_damaged_file_warns_and_gives_empty_list(self):
        with open(os.path.join(HERE, "damaged_tasks.json"), encoding="utf-8") as f:
            text = f.read()
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(text)
        with patch("sys.stdout", new=StringIO()) as out:
            self.assertEqual(todo.load_tasks(self.path), [])
        self.assertIn("damaged", out.getvalue())

    def test_save_and_reload(self):
        tasks = self.sample()
        todo.save_tasks(tasks, self.path)
        self.assertEqual(todo.load_tasks(self.path), tasks)
        self.assertEqual(os.listdir(self.dir.name), ["tasks.json"])  # no temp file left

    def test_add_gets_id_7_and_saves(self):
        tasks = self.sample()
        with patch("builtins.input", return_value="2026-12-11"), patch("sys.stdout", new=StringIO()):
            todo.cmd_add(tasks, "Read the library book", self.path)
        self.assertEqual(tasks[-1]["id"], 7)
        self.assertEqual(todo.load_tasks(self.path)[-1]["due"], "2026-12-11")

    def test_done_moves_to_done_group(self):
        tasks = self.sample()
        with patch("sys.stdout", new=StringIO()):
            todo.cmd_done(tasks, "4", self.path)
        ids = [t["id"] for t in todo.sorted_for_list(tasks)]
        self.assertEqual(ids, [6, 1, 3, 4, 2, 5])

    def test_delete_keeps_other_ids(self):
        tasks = self.sample()
        with patch("sys.stdout", new=StringIO()):
            todo.cmd_delete(tasks, "3", self.path)
        self.assertEqual(sorted(t["id"] for t in tasks), [1, 2, 4, 5, 6])

    def test_unknown_id_and_bad_input_do_not_crash(self):
        tasks = self.sample()
        with patch("sys.stdout", new=StringIO()) as out:
            todo.cmd_done(tasks, "99", self.path)
            todo.cmd_delete(tasks, "abc", self.path)
        self.assertIn("No task with id 99", out.getvalue())
        self.assertIn("Use a number, for example: delete 3", out.getvalue())


if __name__ == "__main__":
    unittest.main()
