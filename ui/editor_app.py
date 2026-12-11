import os
import sys
import time
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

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


class TextEditorApp:
    """Giao diện Trình soạn thảo văn bản dùng Danh sách liên kết kép & Ngăn xếp."""

    def __init__(self, root):
        self.root = root
        self.root.title("Trình Soạn Thảo Văn Bản - CTDL & Giải Thuật (Nhóm 8)")
        self.root.geometry("1120x680")
        self.root.configure(bg="#F8F9FA")

        self.dll = DoublyLinkedList()
        self.history = HistoryManager(max_history=200)
        self.is_filtered = False

        self._build_ui()
        self._bind_shortcuts()

        # Khởi tạo sẵn 15 dòng dữ liệu mẫu để thao tác ngay
        self.dll.from_list(generate_sample_lines(n=15, seed=42))
        self._refresh_listbox("Sẵn sàng. Đã nạp 15 dòng dữ liệu mẫu.")

    def _style_btn(self, parent, text, cmd, bg="#FFFFFF", fg="#374151", border="#D1D5DB", bold=False):
        """Hàm phụ tạo nút bấm phẳng viền mảnh theo phong cách Light Mode."""
        font_cfg = ("Segoe UI", 9, "bold") if bold else ("Segoe UI", 9)
        return tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=bg,
            fg=fg,
            activebackground="#E8F0FE",
            activeforeground="#1F2937",
            relief=tk.SOLID,
            bd=1,
            highlightbackground=border,
            padx=9,
            pady=4,
            font=font_cfg,
            cursor="hand2",
        )

    def _build_ui(self):
        # 1. THANH ĐIỀU KHIỂN HÀNG 1: Tệp | Undo/Redo/Đảo ngược | Đo hiệu năng
        top_bar = tk.Frame(self.root, padx=14, pady=8, bg="#FFFFFF", highlightbackground="#DFE3E8", highlightthickness=1)
        top_bar.pack(fill=tk.X)

        tk.Label(top_bar, text="Tệp:", bg="#FFFFFF", fg="#6B7280", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(0, 4))
        self._style_btn(top_bar, "Tạo mẫu (N dòng)", self.on_generate_sample).pack(side=tk.LEFT, padx=3)
        self._style_btn(top_bar, "Mở tệp (.txt)", self.on_open_file).pack(side=tk.LEFT, padx=3)
        self._style_btn(top_bar, "Lưu tệp (.txt)", self.on_save_file).pack(side=tk.LEFT, padx=3)

        tk.Frame(top_bar, width=16, bg="#FFFFFF").pack(side=tk.LEFT)

        self.btn_undo = self._style_btn(top_bar, "↶ Undo (Ctrl+Z)", self.on_undo)
        self.btn_undo.pack(side=tk.LEFT, padx=3)

        self.btn_redo = self._style_btn(top_bar, "↷ Redo (Ctrl+Y)", self.on_redo)
        self.btn_redo.pack(side=tk.LEFT, padx=3)

        self._style_btn(top_bar, "⇅ Đảo ngược văn bản", self.on_reverse_text).pack(side=tk.LEFT, padx=3)

        self._style_btn(
            top_bar,
            "📊 Đo hiệu năng & Biểu đồ",
            self.on_open_benchmark,
            bg="#1A73E8",
            fg="#FFFFFF",
            border="#1A73E8",
            bold=True,
        ).pack(side=tk.RIGHT, padx=3)

        # 2. THANH ĐIỀU KHIỂN HÀNG 2: Tìm kiếm, Thay thế & Sắp xếp
        algo_bar = tk.Frame(self.root, padx=14, pady=8, bg="#F8F9FA")
        algo_bar.pack(fill=tk.X)

        tk.Label(algo_bar, text="Từ khóa:", bg="#F8F9FA", fg="#6B7280", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        tk.Entry(
            algo_bar, textvariable=self.search_var, width=18, bg="#FFFFFF", fg="#1F2937",
            relief=tk.SOLID, bd=1, font=("Segoe UI", 10)
        ).pack(side=tk.LEFT, padx=4, ipady=2)

        self._style_btn(algo_bar, "Tìm tuần tự", self.on_linear_search).pack(side=tk.LEFT, padx=2)
        self._style_btn(algo_bar, "Tìm nhị phân (tiền tố)", self.on_binary_search).pack(side=tk.LEFT, padx=2)

        tk.Label(algo_bar, text="Thay thế:", bg="#F8F9FA", fg="#6B7280", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(8, 0))
        self.replace_var = tk.StringVar()
        tk.Entry(
            algo_bar, textvariable=self.replace_var, width=15, bg="#FFFFFF", fg="#1F2937",
            relief=tk.SOLID, bd=1, font=("Segoe UI", 10)
        ).pack(side=tk.LEFT, padx=4, ipady=2)

        self._style_btn(algo_bar, "Thay thế", self.on_replace_text).pack(side=tk.LEFT, padx=2)
        self._style_btn(algo_bar, "Hiện tất cả", self.on_show_all).pack(side=tk.LEFT, padx=2)

        tk.Frame(algo_bar, width=12, bg="#F8F9FA").pack(side=tk.LEFT)

        self._style_btn(algo_bar, "Merge (A-Z)", lambda: self.on_sort("merge", False)).pack(side=tk.LEFT, padx=2)
        self._style_btn(algo_bar, "Merge (Z-A)", lambda: self.on_sort("merge", True)).pack(side=tk.LEFT, padx=2)
        self._style_btn(algo_bar, "Quick (A-Z)", lambda: self.on_sort("quick", False)).pack(side=tk.LEFT, padx=2)
        self._style_btn(algo_bar, "Quick (Z-A)", lambda: self.on_sort("quick", True)).pack(side=tk.LEFT, padx=2)

        # 3. KHUNG HIỂN THỊ DANH SÁCH DÒNG VĂN BẢN Ở GIỮA
        center_wrap = tk.Frame(self.root, padx=14, pady=4, bg="#F8F9FA")
        center_wrap.pack(fill=tk.BOTH, expand=True)

        list_card = tk.Frame(center_wrap, bg="#FFFFFF", highlightbackground="#DFE3E8", highlightthickness=1)
        list_card.pack(fill=tk.BOTH, expand=True)

        # Thanh tiêu đề cột STT & Nội dung
        header_row = tk.Frame(list_card, bg="#F3F4F6", pady=6, padx=10)
        header_row.pack(fill=tk.X)
        tk.Label(header_row, text="STT   |   Nội dung dòng văn bản (DoublyLinkedList)", bg="#F3F4F6", fg="#6B7280", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)

        tk.Frame(list_card, height=1, bg="#EEF2F6").pack(fill=tk.X)

        scrollbar = tk.Scrollbar(list_card)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox = tk.Listbox(
            list_card,
            font=("Consolas", 11),
            bg="#FFFFFF",
            fg="#1F2937",
            selectbackground="#E8F0FE",
            selectforeground="#1F2937",
            bd=0,
            highlightthickness=0,
            activestyle="none",
            yscrollcommand=scrollbar.set,
            selectmode=tk.SINGLE,
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=6)
        scrollbar.config(command=self.listbox.yview)
        self.listbox.bind("<<ListboxSelect>>", self.on_select_line)

        # 4. KHUNG CHỈNH SỬA DÒNG Ở DƯỚI CÙNG
        edit_wrap = tk.Frame(self.root, padx=14, pady=8, bg="#F8F9FA")
        edit_wrap.pack(fill=tk.X)

        edit_frame = tk.Frame(
            edit_wrap, bg="#FFFFFF", padx=12, pady=10,
            highlightbackground="#DFE3E8", highlightthickness=1
        )
        edit_frame.pack(fill=tk.X)

        tk.Label(edit_frame, text="Vị trí (Index):", bg="#FFFFFF", fg="#6B7280", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, sticky=tk.W)
        self.index_var = tk.StringVar(value="0")
        tk.Entry(
            edit_frame, textvariable=self.index_var, width=8, bg="#FFFFFF", fg="#1F2937",
            relief=tk.SOLID, bd=1, font=("Consolas", 10), justify=tk.CENTER
        ).grid(row=0, column=1, padx=(6, 14), ipady=2)

        tk.Label(edit_frame, text="Nội dung dòng:", bg="#FFFFFF", fg="#6B7280", font=("Segoe UI", 9, "bold")).grid(row=0, column=2, sticky=tk.W)
        self.line_var = tk.StringVar()
        tk.Entry(
            edit_frame, textvariable=self.line_var, width=82, bg="#FFFFFF", fg="#1F2937",
            relief=tk.SOLID, bd=1, font=("Segoe UI", 10)
        ).grid(row=0, column=3, padx=6, ipady=2, sticky=tk.EW)
        edit_frame.columnconfigure(3, weight=1)

        btn_box = tk.Frame(edit_frame, bg="#FFFFFF")
        btn_box.grid(row=1, column=0, columnspan=4, pady=(8, 0), sticky=tk.W)

        self._style_btn(btn_box, "+ Thêm cuối dòng", self.on_append_line, bold=True).pack(side=tk.LEFT, padx=(0, 4))
        self._style_btn(btn_box, "↳ Chèn tại vị trí", self.on_insert_line).pack(side=tk.LEFT, padx=4)
        self._style_btn(btn_box, "✎ Sửa dòng", self.on_update_line).pack(side=tk.LEFT, padx=4)
        self._style_btn(
            btn_box, "✕ Xóa dòng", self.on_delete_line,
            bg="#FEF2F2", fg="#B91C1C", border="#FECACA", bold=True
        ).pack(side=tk.LEFT, padx=4)

        # 5. THANH TRẠNG THÁI DƯỚI CÙNG
        self.status_var = tk.StringVar()
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            bg="#FFFFFF",
            fg="#6B7280",
            highlightbackground="#DFE3E8",
            highlightthickness=1,
            anchor=tk.W,
            padx=14,
            pady=5,
            font=("Segoe UI", 9),
        )
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def _bind_shortcuts(self):
        self.root.bind("<Control-z>", lambda e: self.on_undo())
        self.root.bind("<Control-y>", lambda e: self.on_redo())

    def _refresh_listbox(self, message=""):
        self.is_filtered = False
        self.listbox.delete(0, tk.END)
        lines = self.dll.to_list()
        for idx, text in enumerate(lines):
            self.listbox.insert(tk.END, f"{idx:04d}  |  {text}")
            if idx % 2 == 1:
                self.listbox.itemconfig(idx, bg="#FAFBFD")

        self.btn_undo.config(state=tk.NORMAL if self.history.can_undo() else tk.DISABLED)
        self.btn_redo.config(state=tk.NORMAL if self.history.can_redo() else tk.DISABLED)
        self.status_var.set(
            f"{message}   |   Tổng số dòng: {len(self.dll)}   |   "
            f"Undo stack: {len(self.history.undo_stack)}   |   Redo stack: {len(self.history.redo_stack)}"
        )

    def on_select_line(self, _event):
        sel = self.listbox.curselection()
        if not sel:
            return
        raw = self.listbox.get(sel[0])
        parts = raw.split("  |  ", 1)
        if len(parts) == 2:
            self.index_var.set(str(int(parts[0])))
            self.line_var.set(parts[1])

    def _get_index(self):
        try:
            return int(self.index_var.get().strip())
        except ValueError:
            messagebox.showerror("Lỗi nhập liệu", "Vị trí Index phải là số nguyên.")
            return None

    def on_append_line(self):
        text = self.line_var.get()
        idx = len(self.dll)
        t0 = time.perf_counter()
        self.history.do_insert(self.dll, idx, text)
        dt = (time.perf_counter() - t0) * 1000.0
        self.line_var.set("")
        self._refresh_listbox(f"Đã thêm dòng vào cuối ({dt:.3f} ms).")

    def on_insert_line(self):
        idx = self._get_index()
        if idx is None:
            return
        if idx < 0 or idx > len(self.dll):
            messagebox.showerror("Lỗi vị trí", f"Index phải nằm trong [0..{len(self.dll)}].")
            return
        text = self.line_var.get()
        t0 = time.perf_counter()
        self.history.do_insert(self.dll, idx, text)
        dt = (time.perf_counter() - t0) * 1000.0
        self._refresh_listbox(f"Đã chèn tại index {idx} ({dt:.3f} ms).")

    def on_update_line(self):
        idx = self._get_index()
        if idx is None:
            return
        if idx < 0 or idx >= len(self.dll):
            messagebox.showerror("Lỗi vị trí", f"Index phải nằm trong [0..{len(self.dll) - 1}].")
            return
        new_text = self.line_var.get()
        t0 = time.perf_counter()
        self.history.do_update(self.dll, idx, new_text)
        dt = (time.perf_counter() - t0) * 1000.0
        self._refresh_listbox(f"Đã cập nhật dòng {idx} ({dt:.3f} ms).")

    def on_delete_line(self):
        idx = self._get_index()
        if idx is None:
            return
        if idx < 0 or idx >= len(self.dll):
            messagebox.showerror("Lỗi vị trí", f"Index phải nằm trong [0..{len(self.dll) - 1}].")
            return
        t0 = time.perf_counter()
        self.history.do_delete(self.dll, idx)
        dt = (time.perf_counter() - t0) * 1000.0
        self._refresh_listbox(f"Đã xóa dòng {idx} ({dt:.3f} ms).")

    def on_undo(self):
        if self.history.undo(self.dll):
            self._refresh_listbox("Đã hoàn tác (Undo).")

    def on_redo(self):
        if self.history.redo(self.dll):
            self._refresh_listbox("Đã làm lại (Redo).")

    def on_reverse_text(self):
        if len(self.dll) <= 1:
            return
        t0 = time.perf_counter()
        reversed_lines = list(reversed(self.dll.to_list()))
        self.history.do_replace_all(self.dll, reversed_lines)
        dt = (time.perf_counter() - t0) * 1000.0
        self._refresh_listbox(f"Đã đảo ngược toàn bộ văn bản ({dt:.3f} ms).")

    def on_sort(self, algo_name, reverse):
        if len(self.dll) <= 1:
            return
        lines = self.dll.to_list()
        t0 = time.perf_counter()
        if algo_name == "merge":
            sorted_lines = merge_sort(lines, reverse=reverse)
            label = "Merge Sort"
        else:
            sorted_lines = quick_sort(lines, reverse=reverse)
            label = "Quick Sort"
        dt = (time.perf_counter() - t0) * 1000.0

        self.history.do_replace_all(self.dll, sorted_lines)
        order = "Z-A" if reverse else "A-Z"
        self._refresh_listbox(f"Đã sắp xếp bằng {label} ({order}) trong {dt:.3f} ms.")

    def on_linear_search(self):
        kw = self.search_var.get().strip()
        if not kw:
            messagebox.showinfo("Thông báo", "Vui lòng nhập từ khóa cần tìm.")
            return
        lines = self.dll.to_list()
        t0 = time.perf_counter()
        matches = linear_search(lines, kw, case_sensitive=False)
        dt = (time.perf_counter() - t0) * 1000.0

        self.is_filtered = True
        self.listbox.delete(0, tk.END)
        for idx, text in matches:
            self.listbox.insert(tk.END, f"{idx:04d}  |  {text}")
        self.status_var.set(
            f"Tìm tuần tự '{kw}': thấy {len(matches)} kết quả trong {dt:.3f} ms. (Bấm 'Hiện tất cả' để quay lại)"
        )

    def on_binary_search(self):
        prefix = self.search_var.get().strip()
        if not prefix:
            messagebox.showinfo("Thông báo", "Vui lòng nhập tiền tố đầu dòng cần tìm.")
            return
        lines = self.dll.to_list()
        if lines != sorted(lines):
            if messagebox.askyesno(
                "Yêu cầu sắp xếp",
                "Tìm kiếm nhị phân yêu cầu văn bản đã sắp xếp A-Z.\nBạn có muốn tự động sắp xếp trước khi tìm không?",
            ):
                lines = merge_sort(lines, reverse=False)
                self.history.do_replace_all(self.dll, lines)
            else:
                return

        t0 = time.perf_counter()
        matches = binary_search_prefix(lines, prefix)
        dt = (time.perf_counter() - t0) * 1000.0

        self.is_filtered = True
        self.listbox.delete(0, tk.END)
        for idx, text in matches:
            self.listbox.insert(tk.END, f"{idx:04d}  |  {text}")
        self.status_var.set(
            f"Tìm nhị phân tiền tố '{prefix}': thấy {len(matches)} kết quả trong {dt:.3f} ms."
        )

    def on_replace_text(self):
        old_kw = self.search_var.get()
        new_kw = self.replace_var.get()
        if not old_kw:
            messagebox.showinfo("Thông báo", "Vui lòng nhập từ cần tìm vào ô 'Từ khóa'.")
            return
        lines = self.dll.to_list()
        t0 = time.perf_counter()
        count = 0
        updated = []
        for line in lines:
            if old_kw in line:
                count += 1
                updated.append(line.replace(old_kw, new_kw))
            else:
                updated.append(line)
        dt = (time.perf_counter() - t0) * 1000.0

        if count == 0:
            self.status_var.set(f"Không tìm thấy '{old_kw}' để thay thế.")
            return
        self.history.do_replace_all(self.dll, updated)
        self._refresh_listbox(f"Đã thay thế '{old_kw}' -> '{new_kw}' trên {count} dòng ({dt:.3f} ms).")

    def on_show_all(self):
        self._refresh_listbox("Đang hiển thị toàn bộ văn bản.")

    def on_generate_sample(self):
        n = simpledialog.askinteger(
            "Tạo dữ liệu mẫu",
            "Nhập số dòng muốn tạo (ví dụ 100, 1000, 5000):",
            initialvalue=500,
            minvalue=1,
            maxvalue=50000,
        )
        if n is None:
            return
        t0 = time.perf_counter()
        sample = generate_sample_lines(n=n, seed=42)
        self.history.do_replace_all(self.dll, sample)
        dt = (time.perf_counter() - t0) * 1000.0
        self._refresh_listbox(f"Đã sinh {n} dòng dữ liệu mẫu ({dt:.3f} ms).")

    def on_open_file(self):
        path = filedialog.askopenfilename(
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if not path:
            return
        with open(path, "r", encoding="utf-8") as f:
            lines = [line.rstrip("\r\n") for line in f.readlines()]
        self.history.do_replace_all(self.dll, lines)
        self._refresh_listbox(f"Đã mở tệp: {path}")

    def on_save_file(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not path:
            return
        lines = self.dll.to_list()
        with open(path, "w", encoding="utf-8") as f:
            for line in lines:
                f.write(line + "\n")
        self.status_var.set(f"Đã lưu {len(lines)} dòng vào tệp: {path}")

    def on_open_benchmark(self):
        BenchmarkWindow(self.root)


class BenchmarkWindow(tk.Toplevel):
    """Cửa sổ đo hiệu năng thực nghiệm và vẽ biểu đồ cột so sánh thuật toán."""

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Đo Hiệu Năng & Biểu Đồ So Sánh CTDL - Giải Thuật")
        self.geometry("920x620")
        self.configure(bg="#F8F9FA")

        self.results = run_all_benchmarks([500, 1000, 2000, 4000])
        self._build_ui()

    def _build_ui(self):
        tk.Label(
            self,
            text="BẢNG SO SÁNH THỜI GIAN THỰC THI THỰC NGHIỆM (ĐƠN VỊ: MILI-GIÂY)",
            font=("Segoe UI", 11, "bold"),
            bg="#F8F9FA",
            fg="#1F2937",
            pady=10,
        ).pack()

        cols = (
            "n",
            "dll_ins",
            "list_ins",
            "merge",
            "quick",
            "builtin",
            "linear",
            "binary",
        )
        tree = ttk.Treeview(self, columns=cols, show="headings", height=5)
        headers = {
            "n": "Số dòng (N)",
            "dll_ins": "DLL Chèn đầu O(1)",
            "list_ins": "List Chèn đầu O(n)",
            "merge": "Merge Sort",
            "quick": "Quick Sort",
            "builtin": "Python sorted()",
            "linear": "Tìm tuần tự (200x)",
            "binary": "Tìm nhị phân (200x)",
        }
        for col in cols:
            tree.heading(col, text=headers[col])
            tree.column(col, width=110, anchor=tk.CENTER)

        for r in self.results:
            tree.insert(
                "",
                tk.END,
                values=(
                    r["n"],
                    f"{r['dll_insert_ms']:.3f} ms",
                    f"{r['list_insert_ms']:.3f} ms",
                    f"{r['merge_sort_ms']:.3f} ms",
                    f"{r['quick_sort_ms']:.3f} ms",
                    f"{r['builtin_sort_ms']:.3f} ms",
                    f"{r['linear_search_ms']:.3f} ms",
                    f"{r['binary_search_ms']:.3f} ms",
                ),
            )
        tree.pack(fill=tk.X, padx=14, pady=4)

        ctrl = tk.Frame(self, pady=8, bg="#F8F9FA")
        ctrl.pack()
        tk.Button(
            ctrl,
            text="Biểu đồ 1: So sánh Sắp xếp (Merge vs Quick)",
            bg="#1A73E8",
            fg="white",
            relief=tk.FLAT,
            padx=10,
            pady=4,
            command=lambda: self.draw_chart("sort"),
        ).pack(side=tk.LEFT, padx=6)
        tk.Button(
            ctrl,
            text="Biểu đồ 2: So sánh Chèn đầu (DLL vs List)",
            bg="#FFFFFF",
            fg="#374151",
            relief=tk.SOLID,
            bd=1,
            padx=10,
            pady=4,
            command=lambda: self.draw_chart("insert"),
        ).pack(side=tk.LEFT, padx=6)
        tk.Button(
            ctrl,
            text="Biểu đồ 3: So sánh Tìm kiếm (Tuần tự vs Nhị phân)",
            bg="#FFFFFF",
            fg="#374151",
            relief=tk.SOLID,
            bd=1,
            padx=10,
            pady=4,
            command=lambda: self.draw_chart("search"),
        ).pack(side=tk.LEFT, padx=6)

        self.canvas = tk.Canvas(self, width=880, height=360, bg="#FFFFFF", bd=1, relief=tk.SOLID, highlightbackground="#DFE3E8")
        self.canvas.pack(padx=14, pady=6)
        self.draw_chart("sort")

    def draw_chart(self, mode):
        self.canvas.delete("all")
        w, h = 880, 360
        pad_left, pad_bottom, pad_top = 70, 50, 45
        chart_h = h - pad_bottom - pad_top
        chart_w = w - pad_left - 40

        if mode == "sort":
            title = "So sánh thời gian Sắp xếp (ms - thấp hơn là nhanh hơn)"
            series = [
                ("Merge Sort O(n log n)", "merge_sort_ms", "#1A73E8"),
                ("Quick Sort O(n log n)", "quick_sort_ms", "#34A853"),
            ]
        elif mode == "insert":
            title = "So sánh Chèn đầu N phần tử: DoublyLinkedList O(1) vs Python List O(n)"
            series = [
                ("DoublyLinkedList O(1)", "dll_insert_ms", "#1A73E8"),
                ("Python List O(n)", "list_insert_ms", "#EA4335"),
            ]
        else:
            title = "So sánh Tìm kiếm 200 lần: Tuần tự O(n) vs Nhị phân O(log n)"
            series = [
                ("Tìm kiếm tuần tự O(n)", "linear_search_ms", "#FBBC04"),
                ("Tìm kiếm nhị phân O(log n)", "binary_search_ms", "#1A73E8"),
            ]

        self.canvas.create_text(w // 2, 20, text=title, font=("Segoe UI", 10, "bold"), fill="#1F2937")

        lx = pad_left
        for label, _key, color in series:
            self.canvas.create_rectangle(lx, 32, lx + 14, 44, fill=color, outline="")
            self.canvas.create_text(lx + 20, 38, text=label, anchor=tk.W, font=("Segoe UI", 9), fill="#6B7280")
            lx += 240

        self.canvas.create_line(pad_left, pad_top, pad_left, h - pad_bottom, width=1, fill="#DFE3E8")
        self.canvas.create_line(pad_left, h - pad_bottom, w - 20, h - pad_bottom, width=1, fill="#DFE3E8")

        max_val = 0.001
        for r in self.results:
            for _label, key, _color in series:
                if r[key] > max_val:
                    max_val = r[key]

        group_w = chart_w / len(self.results)
        bar_w = 42

        for idx, r in enumerate(self.results):
            cx = pad_left + idx * group_w + group_w / 2
            self.canvas.create_text(
                cx, h - pad_bottom + 18, text=f"N = {r['n']}", font=("Segoe UI", 9, "bold"), fill="#1F2937"
            )

            for s_idx, (_label, key, color) in enumerate(series):
                val = r[key]
                bar_h = (val / max_val) * (chart_h - 20)
                x0 = cx - bar_w + s_idx * (bar_w + 6)
                x1 = x0 + bar_w
                y1 = h - pad_bottom
                y0 = y1 - bar_h

                self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")
                self.canvas.create_text(
                    (x0 + x1) / 2,
                    y0 - 8,
                    text=f"{val:.2f}",
                    font=("Segoe UI", 8),
                    fill="#1F2937",
                )