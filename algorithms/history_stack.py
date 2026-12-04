from core.linked_list import DoublyLinkedList


class StackNode:
    """Một nút trong ngăn xếp liên kết đơn."""

    def __init__(self, data):
        self.data = data
        self.next = None


class CustomStack:
    """Ngăn xếp (LIFO) tự cài đặt bằng danh sách liên kết đơn."""

    def __init__(self, max_size=200):
        self.top = None
        self.size = 0
        self.max_size = max_size

    def __len__(self):
        return self.size

    def is_empty(self):
        return self.top is None

    def push(self, item):
        """Đẩy một phần tử vào đỉnh ngăn xếp - O(1)."""
        new_node = StackNode(item)
        new_node.next = self.top
        self.top = new_node
        self.size += 1

        if self.size > self.max_size:
            curr = self.top
            count = 1
            while curr is not None and count < self.max_size:
                curr = curr.next
                count += 1
            if curr is not None:
                curr.next = None
                self.size = self.max_size

    def pop(self):
        """Lấy và xóa phần tử ở đỉnh ngăn xếp - O(1)."""
        if self.is_empty():
            raise IndexError("Ngăn xếp rỗng, không thể lấy phần tử.")
        value = self.top.data
        self.top = self.top.next
        self.size -= 1
        return value

    def peek(self):
        """Xem phần tử ở đỉnh ngăn xếp - O(1)."""
        if self.is_empty():
            raise IndexError("Ngăn xếp rỗng.")
        return self.top.data

    def clear(self):
        """Làm rỗng ngăn xếp - O(1)."""
        self.top = None
        self.size = 0


class EditAction:
    """Đối tượng lưu thông tin một bước chỉnh sửa."""

    def __init__(self, action_type, index, old_data, new_data):
        self.action_type = action_type
        self.index = index
        self.old_data = old_data
        self.new_data = new_data


class HistoryManager:
    """Quản lý Undo và Redo bằng hai ngăn xếp."""

    def __init__(self, max_history=200):
        self.undo_stack = CustomStack(max_history)
        self.redo_stack = CustomStack(max_history)

    def can_undo(self):
        return not self.undo_stack.is_empty()

    def can_redo(self):
        return not self.redo_stack.is_empty()

    def _record(self, action):
        self.undo_stack.push(action)
        self.redo_stack.clear()

    def do_insert(self, dll, index, text):
        dll.insert_at(index, text)
        self._record(EditAction("insert", index, None, text))

    def do_delete(self, dll, index):
        deleted_text = dll.delete_at(index)
        self._record(EditAction("delete", index, deleted_text, None))
        return deleted_text

    def do_update(self, dll, index, new_text):
        old_text = dll.update_at(index, new_text)
        self._record(EditAction("update", index, old_text, new_text))
        return old_text

    def do_replace_all(self, dll, new_lines):
        old_lines = dll.to_list()
        dll.from_list(new_lines)
        self._record(EditAction("replace_all", 0, old_lines, list(new_lines)))

    def undo(self, dll):
        if not self.can_undo():
            return False

        action = self.undo_stack.pop()
        if action.action_type == "insert":
            dll.delete_at(action.index)
        elif action.action_type == "delete":
            dll.insert_at(action.index, action.old_data)
        elif action.action_type == "update":
            dll.update_at(action.index, action.old_data)
        elif action.action_type == "replace_all":
            dll.from_list(action.old_data)

        self.redo_stack.push(action)
        return True

    def redo(self, dll):
        if not self.can_redo():
            return False

        action = self.redo_stack.pop()
        if action.action_type == "insert":
            dll.insert_at(action.index, action.new_data)
        elif action.action_type == "delete":
            dll.delete_at(action.index)
        elif action.action_type == "update":
            dll.update_at(action.index, action.new_data)
        elif action.action_type == "replace_all":
            dll.from_list(action.new_data)

        self.undo_stack.push(action)
        return True