import os
import sys
import tempfile
import unittest

# Đảm bảo import được thư mục core dù chạy lệnh từ bất kỳ thư mục nào
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.linked_list import DoublyLinkedList
from core.file_manager import (
    generate_sample_dll,
    generate_sample_lines,
    read_file_to_dll,
    write_dll_to_file,
)


class TestDoublyLinkedListAndFile(unittest.TestCase):
    def setUp(self) -> None:
        self.dll = DoublyLinkedList()

    def test_01_init_empty(self) -> None:
        self.assertEqual(len(self.dll), 0)
        self.assertIsNone(self.dll.head)
        self.assertIsNone(self.dll.tail)
        self.assertEqual(self.dll.to_list(), [])

    def test_02_append_lines(self) -> None:
        self.dll.append("Dòng 1")
        self.dll.append("Dòng 2")
        self.dll.append("Dòng 3")
        self.assertEqual(len(self.dll), 3)
        self.assertEqual(self.dll.to_list(), ["Dòng 1", "Dòng 2", "Dòng 3"])

    def test_03_insert_at_positions(self) -> None:
        self.dll.insert_at(0, "Giữa")
        self.dll.insert_at(0, "Đầu")
        self.dll.insert_at(2, "Cuối")
        self.dll.insert_at(2, "Chèn giữa")
        self.assertEqual(self.dll.to_list(), ["Đầu", "Giữa", "Chèn giữa", "Cuối"])

    def test_04_insert_out_of_bounds(self) -> None:
        with self.assertRaises(IndexError):
            self.dll.insert_at(-1, "Lỗi")
        with self.assertRaises(IndexError):
            self.dll.insert_at(1, "Lỗi")

    def test_05_update_at(self) -> None:
        self.dll.from_list(["Cũ 0", "Cũ 1", "Cũ 2"])
        old_val = self.dll.update_at(1, "Mới 1")
        self.assertEqual(old_val, "Cũ 1")
        self.assertEqual(self.dll.get_at(1), "Mới 1")

    def test_06_delete_at_head_middle_tail(self) -> None:
        self.dll.from_list(["A", "B", "C", "D"])
        self.assertEqual(self.dll.delete_at(1), "B")  # Xóa giữa
        self.assertEqual(self.dll.delete_at(0), "A")  # Xóa đầu
        self.assertEqual(self.dll.delete_at(1), "D")  # Xóa cuối
        self.assertEqual(self.dll.to_list(), ["C"])
        self.assertEqual(self.dll.delete_at(0), "C")  # Xóa phần tử cuối cùng
        self.assertEqual(len(self.dll), 0)
        self.assertIsNone(self.dll.head)
        self.assertIsNone(self.dll.tail)

    def test_07_get_at_out_of_bounds(self) -> None:
        self.dll.append("Một dòng")
        with self.assertRaises(IndexError):
            self.dll.get_at(1)

    def test_08_reverse_iterative(self) -> None:
        self.dll.from_list(["1", "2", "3", "4"])
        self.dll.reverse_iterative()
        self.assertEqual(self.dll.to_list(), ["4", "3", "2", "1"])
        self.assertEqual(self.dll.head.data, "4")  # type: ignore
        self.assertEqual(self.dll.tail.data, "1")  # type: ignore

    def test_09_reverse_recursive_small(self) -> None:
        self.dll.from_list(["A", "B", "C"])
        self.dll.reverse_recursive()
        self.assertEqual(self.dll.to_list(), ["C", "B", "A"])
        self.assertEqual(self.dll.head.data, "C")  # type: ignore
        self.assertEqual(self.dll.tail.data, "A")  # type: ignore

    def test_10_reverse_recursive_limit(self) -> None:
        large_dll = generate_sample_dll(n=950, seed=42)
        with self.assertRaises(RecursionError):
            large_dll.reverse_recursive()

    def test_11_generate_data_deterministic_seed(self) -> None:
        lines_1 = generate_sample_lines(n=50, seed=42)
        lines_2 = generate_sample_lines(n=50, seed=42)
        self.assertEqual(len(lines_1), 50)
        self.assertEqual(lines_1, lines_2)

    def test_12_file_read_write_utf8(self) -> None:
        self.dll.from_list(["Xin chào Việt Nam", "Cấu trúc dữ liệu & Giải thuật", "BAM107"])
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
            tmp_path = tmp.name

        try:
            write_dll_to_file(tmp_path, self.dll)
            loaded_dll = read_file_to_dll(tmp_path)
            self.assertEqual(loaded_dll.to_list(), self.dll.to_list())
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)


if __name__ == "__main__":
    unittest.main(verbosity=2)