from typing import List, Optional


class Node:
    """Đại diện cho một dòng văn bản trong danh sách móc nối đôi."""

    def __init__(self, data: str) -> None:
        self.data: str = data
        self.prev: Optional["Node"] = None
        self.next: Optional["Node"] = None


class DoublyLinkedList:
    """Danh sách móc nối đôi lưu trữ các dòng văn bản của trình soạn thảo."""

    def __init__(self) -> None:
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None
        self.size: int = 0

    def __len__(self) -> int:
        return self.size

    def clear(self) -> None:
        """Xóa toàn bộ nội dung danh sách."""
        self.head = None
        self.tail = None
        self.size = 0

    def _get_node(self, index: int) -> Node:
        """Lấy nút tại vị trí index (0-based), tối ưu duyệt từ đầu hoặc cuối."""
        if index < 0 or index >= self.size:
            raise IndexError(f"Chỉ số dòng {index} nằm ngoài phạm vi (0..{self.size - 1}).")

        if index < self.size // 2:
            curr = self.head
            for _ in range(index):
                curr = curr.next  # type: ignore
        else:
            curr = self.tail
            for _ in range(self.size - 1 - index):
                curr = curr.prev  # type: ignore
        return curr  # type: ignore

    def get_at(self, index: int) -> str:
        """Lấy nội dung chuỗi tại dòng index."""
        return self._get_node(index).data

    def append(self, text: str) -> None:
        """Thêm một dòng mới vào cuối văn bản - O(1)."""
        new_node = Node(text)
        if self.size == 0:
            self.head = self.tail = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node  # type: ignore
            self.tail = new_node
        self.size += 1

    def insert_at(self, index: int, text: str) -> None:
        """Chèn một dòng mới vào vị trí index (0 <= index <= size) - O(n)."""
        if index < 0 or index > self.size:
            raise IndexError(f"Không thể chèn tại vị trí {index}.")

        if index == self.size:
            self.append(text)
            return

        new_node = Node(text)
        if index == 0:
            new_node.next = self.head
            self.head.prev = new_node  # type: ignore
            self.head = new_node
        else:
            target = self._get_node(index)
            prev_node = target.prev
            new_node.prev = prev_node
            new_node.next = target
            prev_node.next = new_node  # type: ignore
            target.prev = new_node
        self.size += 1

    def delete_at(self, index: int) -> str:
        """Xóa dòng tại vị trí index và trả về nội dung dòng đã xóa - O(n)."""
        target = self._get_node(index)
        deleted_text = target.data

        if self.size == 1:
            self.head = self.tail = None
        elif target is self.head:
            self.head = self.head.next
            self.head.prev = None  # type: ignore
        elif target is self.tail:
            self.tail = self.tail.prev
            self.tail.next = None  # type: ignore
        else:
            target.prev.next = target.next  # type: ignore
            target.next.prev = target.prev  # type: ignore

        self.size -= 1
        return deleted_text

    def update_at(self, index: int, new_text: str) -> str:
        """Cập nhật nội dung dòng tại index và trả về nội dung cũ - O(n)."""
        target = self._get_node(index)
        old_text = target.data
        target.data = new_text
        return old_text

    def to_list(self) -> List[str]:
        """Chuyển toàn bộ danh sách móc nối đôi thành list Python - O(n)."""
        result: List[str] = []
        curr = self.head
        while curr is not None:
            result.append(curr.data)
            curr = curr.next
        return result

    def from_list(self, lines: List[str]) -> None:
        """Nạp dữ liệu từ một list chuỗi vào danh sách móc nối đôi - O(n)."""
        self.clear()
        for line in lines:
            self.append(line)

    def reverse_iterative(self) -> None:
        """Đảo ngược thứ tự các dòng bằng vòng lặp - Thời gian O(n), Bộ nhớ phụ O(1)."""
        if self.size <= 1:
            return

        curr = self.head
        while curr is not None:
            curr.prev, curr.next = curr.next, curr.prev
            curr = curr.prev  # Sau khi đổi chỗ, node kế tiếp nằm ở prev

        self.head, self.tail = self.tail, self.head

    def reverse_recursive(self) -> None:
        """Đảo ngược thứ tự các dòng bằng đệ quy (dùng cho n nhỏ) - Bộ nhớ O(n)."""
        if self.size > 900:
            raise RecursionError(
                "Kích thước danh sách vượt ngưỡng đệ quy an toàn (n > 900). Hãy dùng reverse_iterative()."
            )
        if self.size <= 1:
            return

        self.tail = self.head
        self.head = self._reverse_recursive_node(self.head)

    def _reverse_recursive_node(self, node: Optional[Node]) -> Optional[Node]:
        if node is None:
            return None
        node.prev, node.next = node.next, node.prev
        if node.prev is None:
            return node
        return self._reverse_recursive_node(node.prev)