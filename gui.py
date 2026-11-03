import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os

from lexer import LexError, tokenize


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

        bg_color = style.lookup("TFrame", "background")

        self.root.configure(bg=bg_color)

        style.configure(".", background=bg_color, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", font=("Consolas", 10), rowheight=24)

    def _build_ui(self):
        # Top Toolbar
        toolbar = ttk.Frame(self.root, padding=(10, 8))
        toolbar.pack(side=tk.TOP, fill=tk.X)

        self.load_btn = ttk.Button(
            toolbar, text="Open .lol File", command=self.load_file
        )
        self.load_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.file_label = ttk.Label(
            toolbar, text="No file loaded", foreground="gray"
        )
        self.file_label.pack(side=tk.LEFT)

        self.run_btn = ttk.Button(
            toolbar, text="▶ Run Lexer", command=self.run_lexer
        )
        self.run_btn.pack(side=tk.RIGHT)

        # Paned Workspace
        paned_window = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # Left Pane: Code Editor
        editor_frame = ttk.LabelFrame(paned_window, text="LOLCode Editor", padding=5)
        paned_window.add(editor_frame, weight=3)

        editor_scroll = ttk.Scrollbar(editor_frame, orient=tk.VERTICAL)
        self.editor = tk.Text(
            editor_frame,
            wrap=tk.NONE,
            font=("Consolas", 11),
            undo=True,
            yscrollcommand=editor_scroll.set,
            padx=8,
            pady=8,
        )
        editor_scroll.config(command=self.editor.yview)

        editor_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # sample code for testing
        sample_code = (
            "HAI\n"
            "    WAZZUP\n"
            '        I HAS A var ITZ "Hello LOLCode"\n'
            "    BUHBYE\n"
            "    VISIBLE var\n"
            "KTHXBYE\n"
        )
        self.editor.insert("1.0", sample_code)

        # Right Pane: Lexeme Output Table
        lexer_frame = ttk.LabelFrame(paned_window, text="Lexemes / Tokens", padding=5)
        paned_window.add(lexer_frame, weight=2)

        table_scroll = ttk.Scrollbar(lexer_frame, orient=tk.VERTICAL)
        self.token_table = ttk.Treeview(
            lexer_frame,
            columns=("lexeme", "type", "line"),
            show="headings",
            yscrollcommand=table_scroll.set,
        )
        self.token_table.heading("lexeme", text="Lexeme")
        self.token_table.heading("type", text="Classification")
        self.token_table.heading("line", text="Line")
        self.token_table.column("lexeme", width=150, anchor=tk.W)
        self.token_table.column("type", width=190, anchor=tk.W)
        self.token_table.column("line", width=55, anchor=tk.CENTER, stretch=False)

        table_scroll.config(command=self.token_table.yview)
        table_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.token_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    def load_file(self):
        # Opens a file dialog strictly for .lol files and validates the extension.
        filepath = filedialog.askopenfilename(
            title="Select a LOLCode File",
            filetypes=[("LOLCode Files", "*.lol")],
        )
        if not filepath:
            return

        # ensure the file ends with .lol (case-insensitive)
        if not filepath.lower().endswith(".lol"):
            messagebox.showerror(
                "Invalid File Type",
                "LOLCode source files must have the .lol extension.",
            )
            return

        try:
            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read()

            self.editor.delete("1.0", tk.END)
            self.editor.insert("1.0", content)

            self.current_file = filepath
            self.file_label.config(
                text=os.path.basename(filepath), foreground="black"
            )
        except Exception as e:
            messagebox.showerror("Error Loading File", f"Could not read file:\n{e}")

    def run_lexer(self):
        # Tokenize current editor contents and display live lexer output.
        source_code = self.editor.get("1.0", "end-1c")

        # Clear existing rows in the token table
        for item in self.token_table.get_children():
            self.token_table.delete(item)

        try:
            tokens = tokenize(source_code)
        except LexError as error:
            messagebox.showerror("Lexical Error", str(error))
            return

        for token in tokens:
            lexeme = r"\n" if token["type"] == "NEWLINE" else token["value"]
            self.token_table.insert(
                "",
                tk.END,
                values=(lexeme, token["type"], token["line"]),
            )

if __name__ == "__main__":
    # Linux/Ubuntu users: if tkinter is missing, run `sudo apt-get install python3-tk`
    root = tk.Tk()
    app = LOLCodeIDE(root)
    root.mainloop()
