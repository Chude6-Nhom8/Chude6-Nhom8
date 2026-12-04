import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from algorithms.algorithms import (
    binary_search_exact,
    binary_search_prefix,
    linear_search,
    merge_sort,
    quick_sort,
)
from core.file_manager import generate_sample_lines


def verify_sorting(n=1000, seed=42):
    data = generate_sample_lines(n=n, seed=seed)
    expected_asc = sorted(data)
    expected_desc = sorted(data, reverse=True)

    assert merge_sort(data, reverse=False) == expected_asc
    assert merge_sort(data, reverse=True) == expected_desc
    assert quick_sort(data, reverse=False) == expected_asc
    assert quick_sort(data, reverse=True) == expected_desc
    return True


def verify_searching(n=1000, seed=42):
    data = generate_sample_lines(n=n, seed=seed)
    sorted_data = sorted(data)

    # 1. Đối chiếu tìm kiếm tuần tự
    keyword = "python"
    expected_linear = []
    for i in range(len(data)):
        if keyword in data[i].lower():
            expected_linear.append((i, data[i]))
    assert linear_search(data, keyword, case_sensitive=False) == expected_linear

    # 2. Đối chiếu tìm kiếm nhị phân chính xác
    target = sorted_data[n // 2]
    idx = binary_search_exact(sorted_data, target)
    assert idx != -1 and sorted_data[idx] == target
    assert binary_search_exact(sorted_data, "KHONG_TON_TAI") == -1

    # 3. Đối chiếu tìm kiếm nhị phân theo tiền tố
    prefix = "Dong 0001"
    expected_prefix = []
    for i in range(len(sorted_data)):
        if sorted_data[i].startswith(prefix):
            expected_prefix.append((i, sorted_data[i]))
    assert binary_search_prefix(sorted_data, prefix) == expected_prefix
    return True


def run_all_verifications(n=1000, seed=42):
    return verify_sorting(n, seed) and verify_searching(n, seed)


if __name__ == "__main__":
    if run_all_verifications(n=2000, seed=42):
        print("[OK] Thuật toán Sắp xếp và Tìm kiếm khớp 100% với hàm chuẩn Python!")