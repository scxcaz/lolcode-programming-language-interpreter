import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os


class LOLCodeIDE:
    def __init__(self, root):
        self.root = root
        self.root.title("LOLCode Interpreter - Lexical Analyzer")
        self.root.geometry("950x600")
        self.current_file = None

        self._setup_styles()
        self._build_ui()

    def _setup_styles(self):
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", font=("Consolas", 10), rowheight=24)



if __name__ == "__main__":
    # Linux/Ubuntu users: if tkinter is missing, run `sudo apt-get install python3-tk`
    root = tk.Tk()
    app = LOLCodeIDE(root)
    root.mainloop()