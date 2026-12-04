import random
from typing import List
from core.linked_list import DoublyLinkedList

SAMPLE_WORDS = [
    "thuat", "toan", "cau", "truc", "du", "lieu", "danh", "sach", "moc", "noi",
    "ngan", "xep", "hang", "doi", "sap", "xep", "tim", "kiem", "nhi", "phan",
    "python", "editor", "undo", "redo", "benchmark", "memory", "stack", "node",
    "van", "ban", "chuong", "trinh", "kiem", "thu", "do", "phuc", "tap", "he", "thong"
]


def read_file_to_dll(filepath: str) -> DoublyLinkedList:
    """Đọc tệp văn bản UTF-8 và nạp từng dòng vào DoublyLinkedList."""
    dll = DoublyLinkedList()
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            dll.append(line.rstrip("\r\n"))
    return dll


def write_dll_to_file(filepath: str, dll: DoublyLinkedList) -> None:
    """Ghi toàn bộ các dòng trong DoublyLinkedList ra tệp văn bản UTF-8."""
    with open(filepath, "w", encoding="utf-8") as f:
        curr = dll.head
        while curr is not None:
            f.write(curr.data + "\n")
            curr = curr.next


def generate_sample_lines(n: int, seed: int = 42, words_per_line: int = 8) -> List[str]:
    """Sinh danh sách n dòng văn bản ngẫu nhiên với seed cố định để tái lập kết quả."""
    rng = random.Random(seed)
    lines: List[str] = []
    for i in range(n):
        words = [rng.choice(SAMPLE_WORDS) for _ in range(words_per_line)]
        lines.append(f"Dong {i:06d}: " + " ".join(words))
    return lines


def generate_sample_dll(n: int, seed: int = 42, words_per_line: int = 8) -> DoublyLinkedList:
    """Sinh trực tiếp DoublyLinkedList gồm n dòng văn bản ngẫu nhiên."""
    dll = DoublyLinkedList()
    dll.from_list(generate_sample_lines(n=n, seed=seed, words_per_line=words_per_line))
    return dll