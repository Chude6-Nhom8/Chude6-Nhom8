import time
from algorithms.algorithms import (
    binary_search_exact,
    linear_search,
    merge_sort,
    quick_sort,
)
from core.file_manager import generate_sample_lines
from core.linked_list import DoublyLinkedList


def measure_insert_head(n):
    """Đo thời gian chèn đầu N phần tử: DoublyLinkedList O(1) vs Python list O(n)."""
    lines = generate_sample_lines(n=n, seed=42)

    dll = DoublyLinkedList()
    t0 = time.perf_counter()
    for line in lines:
        dll.insert_at(0, line)
    dll_ms = (time.perf_counter() - t0) * 1000.0

    py_list = []
    t0 = time.perf_counter()
    for line in lines:
        py_list.insert(0, line)
    list_ms = (time.perf_counter() - t0) * 1000.0

    return round(dll_ms, 3), round(list_ms, 3)


def measure_sorting(n):
    """Đo thời gian sắp xếp N dòng: Merge Sort vs Quick Sort vs Python sorted()."""
    lines = generate_sample_lines(n=n, seed=42)

    t0 = time.perf_counter()
    merge_sort(lines)
    merge_ms = (time.perf_counter() - t0) * 1000.0

    t0 = time.perf_counter()
    quick_sort(lines)
    quick_ms = (time.perf_counter() - t0) * 1000.0

    t0 = time.perf_counter()
    sorted(lines)
    builtin_ms = (time.perf_counter() - t0) * 1000.0

    return round(merge_ms, 3), round(quick_ms, 3), round(builtin_ms, 3)


def measure_searching(n, repeats=200):
    """Đo thời gian tìm kiếm lặp lại `repeats` lần: Linear Search vs Binary Search."""
    lines = generate_sample_lines(n=n, seed=42)
    sorted_lines = sorted(lines)
    target = sorted_lines[n // 2]

    t0 = time.perf_counter()
    for _ in range(repeats):
        linear_search(sorted_lines, target, case_sensitive=True)
    linear_ms = (time.perf_counter() - t0) * 1000.0

    t0 = time.perf_counter()
    for _ in range(repeats):
        binary_search_exact(sorted_lines, target)
    binary_ms = (time.perf_counter() - t0) * 1000.0

    return round(linear_ms, 3), round(binary_ms, 3)


def run_all_benchmarks(sizes=None):
    """Chạy toàn bộ kịch bản đo hiệu năng cho danh sách kích thước N."""
    if sizes is None:
        sizes = [500, 1000, 2000, 4000]

    results = []
    for n in sizes:
        dll_ins, list_ins = measure_insert_head(n)
        m_sort, q_sort, py_sort = measure_sorting(n)
        lin_s, bin_s = measure_searching(n, repeats=200)
        results.append(
            {
                "n": n,
                "dll_insert_ms": dll_ins,
                "list_insert_ms": list_ins,
                "merge_sort_ms": m_sort,
                "quick_sort_ms": q_sort,
                "builtin_sort_ms": py_sort,
                "linear_search_ms": lin_s,
                "binary_search_ms": bin_s,
            }
        )
    return results