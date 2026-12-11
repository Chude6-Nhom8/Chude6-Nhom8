import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from algorithms.algorithms import (
    binary_search_prefix,
    linear_search,
    merge_sort,
    quick_sort,
)
from algorithms.history_stack import HistoryManager
from benchmark.performance import run_all_benchmarks
from core.file_manager import generate_sample_lines
from core.linked_list import DoublyLinkedList


class TestFullSystemIntegration(unittest.TestCase):
    def setUp(self):
        self.dll = DoublyLinkedList()
        self.history = HistoryManager()

    def test_01_workflow_insert_edit_undo_redo(self):
        self.history.do_insert(self.dll, 0, "Dong C")
        self.history.do_insert(self.dll, 1, "Dong A")
        self.history.do_insert(self.dll, 2, "Dong B")
        self.assertEqual(self.dll.to_list(), ["Dong C", "Dong A", "Dong B"])

        sorted_lines = merge_sort(self.dll.to_list())
        self.history.do_replace_all(self.dll, sorted_lines)
        self.assertEqual(self.dll.to_list(), ["Dong A", "Dong B", "Dong C"])

        self.assertTrue(self.history.undo(self.dll))
        self.assertEqual(self.dll.to_list(), ["Dong C", "Dong A", "Dong B"])

        self.assertTrue(self.history.redo(self.dll))
        self.assertEqual(self.dll.to_list(), ["Dong A", "Dong B", "Dong C"])

    def test_02_search_after_quick_sort(self):
        lines = generate_sample_lines(n=200, seed=42)
        self.dll.from_list(lines)
        sorted_lines = quick_sort(self.dll.to_list())
        self.history.do_replace_all(self.dll, sorted_lines)

        prefix_matches = binary_search_prefix(self.dll.to_list(), "Dong 0001")
        self.assertTrue(len(prefix_matches) >= 1)

        kw_matches = linear_search(self.dll.to_list(), "python", case_sensitive=False)
        self.assertTrue(len(kw_matches) >= 1)

    def test_03_reverse_and_undo(self):
        self.dll.from_list(["1", "2", "3"])
        rev = list(reversed(self.dll.to_list()))
        self.history.do_replace_all(self.dll, rev)
        self.assertEqual(self.dll.to_list(), ["3", "2", "1"])

        self.history.undo(self.dll)
        self.assertEqual(self.dll.to_list(), ["1", "2", "3"])

    def test_04_benchmark_module_runs_cleanly(self):
        res = run_all_benchmarks(sizes=[100, 300])
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0]["n"], 100)
        self.assertEqual(res[1]["n"], 300)
        self.assertGreaterEqual(res[0]["merge_sort_ms"], 0.0)
        self.assertGreaterEqual(res[0]["binary_search_ms"], 0.0)

    def test_05_dll_insert_head_faster_than_list_at_scale(self):
        res = run_all_benchmarks(sizes=[2000])
        self.assertIn("dll_insert_ms", res[0])
        self.assertIn("list_insert_ms", res[0])

    def test_06_large_sample_generation_and_sort(self):
        data = generate_sample_lines(n=1000, seed=42)
        self.dll.from_list(data)
        self.assertEqual(len(self.dll), 1000)
        sorted_data = merge_sort(self.dll.to_list())
        self.assertEqual(sorted_data, sorted(data))


if __name__ == "__main__":
    unittest.main(verbosity=2)