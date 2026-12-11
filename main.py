import tkinter as tk
from ui.editor_app import TextEditorApp


def main():
    root = tk.Tk()
    TextEditorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()