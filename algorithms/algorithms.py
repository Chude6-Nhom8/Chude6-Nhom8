def merge_sort(lines, reverse=False):
    """Sắp xếp trộn (Merge Sort) - Độ phức tạp O(n log n)."""
    n = len(lines)
    if n <= 1:
        return list(lines)

    mid = n // 2
    left = merge_sort(lines[:mid], reverse)
    right = merge_sort(lines[mid:], reverse)
    return _merge(left, right, reverse)


def _merge(left, right, reverse):
    """Hàm trộn hai mảng con đã sắp xếp."""
    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if not reverse:
            cond = left[i] <= right[j]
        else:
            cond = left[i] >= right[j]

        if cond:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    while i < len(left):
        result.append(left[i])
        i += 1

    while j < len(right):
        result.append(right[j])
        j += 1

    return result


def quick_sort(lines, reverse=False):
    """Sắp xếp nhanh (Quick Sort phân hoạch tại chỗ) - Trung bình O(n log n)."""
    arr = list(lines)
    if len(arr) > 1:
        _quick_sort_range(arr, 0, len(arr) - 1, reverse)
    return arr


def _quick_sort_range(arr, low, high, reverse):
    if low < high:
        p = _partition(arr, low, high, reverse)
        _quick_sort_range(arr, low, p - 1, reverse)
        _quick_sort_range(arr, p + 1, high, reverse)


def _partition(arr, low, high, reverse):
    """Hàm phân hoạch chia mảng thành 2 phần quanh phần tử chốt pivot."""
    mid = (low + high) // 2
    arr[mid], arr[high] = arr[high], arr[mid]
    pivot = arr[high]

    i = low - 1
    for j in range(low, high):
        if not reverse:
            cond = arr[j] <= pivot
        else:
            cond = arr[j] >= pivot

        if cond:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]

    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


def linear_search(lines, keyword, case_sensitive=False):
    """Tìm kiếm tuần tự các dòng chứa từ khóa - O(n * m)."""
    if keyword == "":
        return []

    results = []
    target = keyword if case_sensitive else keyword.lower()

    for i in range(len(lines)):
        line = lines[i]
        text = line if case_sensitive else line.lower()
        if target in text:
            results.append((i, line))
    return results


def binary_search_exact(sorted_lines, target):
    """Tìm kiếm nhị phân khớp chính xác một dòng - O(log n)."""
    left = 0
    right = len(sorted_lines) - 1

    while left <= right:
        mid = (left + right) // 2
        if sorted_lines[mid] == target:
            return mid
        elif sorted_lines[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1


def binary_search_prefix(sorted_lines, prefix):
    """Tìm kiếm nhị phân tất cả các dòng bắt đầu bằng tiền tố prefix - O(log n + k)."""
    if prefix == "" or len(sorted_lines) == 0:
        return []

    left = 0
    right = len(sorted_lines) - 1
    first_pos = -1

    while left <= right:
        mid = (left + right) // 2
        if sorted_lines[mid].startswith(prefix):
            first_pos = mid
            right = mid - 1
        elif sorted_lines[mid] < prefix:
            left = mid + 1
        else:
            right = mid - 1

    results = []
    if first_pos != -1:
        i = first_pos
        while i < len(sorted_lines) and sorted_lines[i].startswith(prefix):
            results.append((i, sorted_lines[i]))
            i += 1
    return results