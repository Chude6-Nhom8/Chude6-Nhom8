import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from algorithms.algorithms import (
    binary_search_exact,
    binary_search_prefix,
    linear_search,
    merge_sort,
    quick_sort,
)
from algorithms.history_stack import CustomStack, HistoryManager
from algorithms.verify_builtin import run_all_verifications
from core.linked_list import DoublyLinkedList


class TestAlgorithmsAndStack(unittest.TestCase):
    def setUp(self):
        self.dll = DoublyLinkedList()
        self.history = HistoryManager()

    def test_01_custom_stack_lifo(self):
        stack = CustomStack()
        self.assertTrue(stack.is_empty())
        stack.push("A")
        stack.push("B")
        self.assertEqual(len(stack), 2)
        self.assertEqual(stack.peek(), "B")
        self.assertEqual(stack.pop(), "B")
        self.assertEqual(stack.pop(), "A")
        self.assertTrue(stack.is_empty())

    def test_02_custom_stack_empty_error(self):
        stack = CustomStack()
        with self.assertRaises(IndexError):
            stack.pop()
        with self.assertRaises(IndexError):
            stack.peek()

    def test_03_undo_redo_insert(self):
        self.history.do_insert(self.dll, 0, "Dòng 1")
        self.history.do_insert(self.dll, 1, "Dòng 2")
        self.assertEqual(self.dll.to_list(), ["Dòng 1", "Dòng 2"])

        self.assertTrue(self.history.undo(self.dll))
        self.assertEqual(self.dll.to_list(), ["Dòng 1"])

        self.assertTrue(self.history.redo(self.dll))
        self.assertEqual(self.dll.to_list(), ["Dòng 1", "Dòng 2"])

    def test_04_undo_redo_delete_and_update(self):
        self.dll.from_list(["A", "B", "C"])
        self.history.do_update(self.dll, 1, "B_sua")
        self.history.do_delete(self.dll, 0)
        self.assertEqual(self.dll.to_list(), ["B_sua", "C"])

        self.history.undo(self.dll)
        self.assertEqual(self.dll.to_list(), ["A", "B_sua", "C"])
        self.history.undo(self.dll)
        self.assertEqual(self.dll.to_list(), ["A", "B", "C"])

    def test_05_redo_cleared_on_new_action(self):
        self.history.do_insert(self.dll, 0, "1")
        self.history.do_insert(self.dll, 1, "2")
        self.history.undo(self.dll)
        self.assertTrue(self.history.can_redo())

        self.history.do_insert(self.dll, 1, "3")
        self.assertFalse(self.history.can_redo())

    def test_06_undo_redo_replace_all(self):
        self.dll.from_list(["C", "A", "B"])
        sorted_lines = merge_sort(self.dll.to_list())
        self.history.do_replace_all(self.dll, sorted_lines)
        self.assertEqual(self.dll.to_list(), ["A", "B", "C"])

        self.history.undo(self.dll)
        self.assertEqual(self.dll.to_list(), ["C", "A", "B"])

    def test_07_merge_sort_asc_desc(self):
        data = ["chuoi", "an", "binh", "an"]
        self.assertEqual(merge_sort(data, reverse=False), ["an", "an", "binh", "chuoi"])
        self.assertEqual(merge_sort(data, reverse=True), ["chuoi", "binh", "an", "an"])

    def test_08_quick_sort_asc_desc(self):
        data = ["d", "b", "a", "c", "b"]
        self.assertEqual(quick_sort(data, reverse=False), ["a", "b", "b", "c", "d"])
        self.assertEqual(quick_sort(data, reverse=True), ["d", "c", "b", "b", "a"])

    def test_09_linear_search_case_insensitive(self):
        lines = ["Xin chào Python", "Cấu trúc dữ liệu", "Học PYTHON cơ bản"]
        res = linear_search(lines, "python", case_sensitive=False)
        self.assertEqual(res, [(0, "Xin chào Python"), (2, "Học PYTHON cơ bản")])

    def test_10_binary_search_exact(self):
        sorted_lines = ["alpha", "beta", "delta", "gamma"]
        self.assertEqual(binary_search_exact(sorted_lines, "delta"), 2)
        self.assertEqual(binary_search_exact(sorted_lines, "omega"), -1)

    def test_11_binary_search_prefix(self):
        sorted_lines = ["app", "apple", "application", "banana", "band"]
        res = binary_search_prefix(sorted_lines, "app")
        self.assertEqual(res, [(0, "app"), (1, "apple"), (2, "application")])

    def test_12_verify_against_python_builtin(self):
        self.assertTrue(run_all_verifications(n=500, seed=42))


if __name__ == "__main__":
    unittest.main(verbosity=2)