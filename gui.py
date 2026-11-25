import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os

import semantics
from lexer import LexError, tokenize
from parser import parse
from semantics import build_symbol_table


class LOLCodeIDE:
    def __init__(self, root):
        self.root = root
        self.root.title("LOLCode Interpreter")
        self.root.geometry("1200x720")
        self.current_file = None

        self._setup_styles()
        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._close)
        self.root.bind("<Control-s>", lambda event: self.save_file())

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

        self.save_btn = ttk.Button(toolbar, text="Save", command=self.save_file)
        self.save_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.file_label = ttk.Label(
            toolbar, text="No file loaded", foreground="gray"
        )
        self.file_label.pack(side=tk.LEFT)

        self.run_btn = ttk.Button(
            toolbar, text="▶ Execute", command=self.execute
        )
        self.run_btn.pack(side=tk.RIGHT)

        # Workspace on top, console below
        main_pane = ttk.PanedWindow(self.root, orient=tk.VERTICAL)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        top_pane = ttk.PanedWindow(main_pane, orient=tk.HORIZONTAL)
        main_pane.add(top_pane, weight=3)

        # Left Pane: Code Editor
        editor_frame = ttk.LabelFrame(top_pane, text="LOLCode Editor", padding=5)
        top_pane.add(editor_frame, weight=3)

        self.editor_scroll = ttk.Scrollbar(editor_frame, orient=tk.VERTICAL)

        # line numbers use the same font and pady as the editor so the rows line up
        self.line_numbers = tk.Text(
            editor_frame,
            width=4,
            font=("Consolas", 11),
            padx=4,
            pady=8,
            state=tk.DISABLED,
            background="#f0f0f0",
            foreground="#888888",
            cursor="arrow",
            takefocus=0,
        )
        self.line_numbers.tag_configure("right", justify=tk.RIGHT)
        for sequence in ("<Button-1>", "<B1-Motion>", "<MouseWheel>"):
            self.line_numbers.bind(sequence, lambda event: "break")

        self.editor = tk.Text(
            editor_frame,
            width=45,
            wrap=tk.NONE,
            font=("Consolas", 11),
            undo=True,
            yscrollcommand=self._on_editor_scroll,
            padx=8,
            pady=8,
        )
        self.editor_scroll.config(command=self.editor.yview)
        self.editor.bind("<<Modified>>", self._on_editor_change)

        self.editor_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)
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
        self._on_editor_change()

        # Middle Pane: Lexeme Output Table
        lexer_frame = ttk.LabelFrame(top_pane, text="Lexemes / Tokens", padding=5)
        top_pane.add(lexer_frame, weight=2)
        self.token_table = self._make_table(
            lexer_frame,
            [("lexeme", "Lexeme", 140), ("type", "Classification", 150), ("line", "Line", 50)],
        )

        # Right Pane: Symbol Table
        symbol_frame = ttk.LabelFrame(top_pane, text="Symbol Table", padding=5)
        top_pane.add(symbol_frame, weight=2)
        self.symbol_table = self._make_table(
            symbol_frame,
            [("identifier", "Identifier", 100), ("value", "Value", 120), ("type", "Type", 80)],
        )

        # Bottom Pane: Console for VISIBLE output, GIMMEH input, and errors
        console_frame = ttk.LabelFrame(main_pane, text="Console", padding=5)
        main_pane.add(console_frame, weight=1)

        console_scroll = ttk.Scrollbar(console_frame, orient=tk.VERTICAL)
        self.console = tk.Text(
            console_frame,
            height=8,
            wrap=tk.WORD,
            font=("Consolas", 10),
            state=tk.DISABLED,
            yscrollcommand=console_scroll.set,
            padx=8,
            pady=8,
        )
        console_scroll.config(command=self.console.yview)

        console_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.console.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # GIMMEH input is typed into the console; Enter sets input_done
        self.waiting_for_input = False
        self.closing = False
        self.input_done = tk.BooleanVar(value=False)
        self.console.bind("<Key>", self._console_key)

    def _on_editor_scroll(self, first, last):
        # moves the scrollbar and the line numbers whenever the editor scrolls
        self.editor_scroll.set(first, last)
        self.line_numbers.yview_moveto(first)

    def _on_editor_change(self, event=None):
        # <<Modified>> only fires again after the modified flag is reset
        self.editor.edit_modified(False)

        line_count = int(self.editor.index("end-1c").split(".")[0])
        numbers = "\n".join(str(number) for number in range(1, line_count + 1))
        self.line_numbers.config(state=tk.NORMAL)
        self.line_numbers.delete("1.0", tk.END)
        self.line_numbers.insert("1.0", numbers, "right")
        self.line_numbers.config(state=tk.DISABLED)
        self.line_numbers.yview_moveto(self.editor.yview()[0])

        # an edit after saving removes the "(saved)" note
        if self.current_file:
            self.file_label.config(text=os.path.basename(self.current_file))

    def _make_table(self, parent, columns):
        # columns is a list of (column id, heading text, width)
        table_scroll = ttk.Scrollbar(parent, orient=tk.VERTICAL)
        table = ttk.Treeview(
            parent,
            columns=[column_id for column_id, _, _ in columns],
            show="headings",
            yscrollcommand=table_scroll.set,
        )
        for column_id, heading, width in columns:
            table.heading(column_id, text=heading)
            table.column(column_id, width=width, anchor=tk.W)

        table_scroll.config(command=table.yview)
        table_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        return table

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

    def save_file(self):
        # Saves to the opened file, or asks for a new .lol file name if none is open
        filepath = self.current_file
        if filepath is None:
            filepath = filedialog.asksaveasfilename(
                title="Save LOLCode File",
                defaultextension=".lol",
                filetypes=[("LOLCode Files", "*.lol")],
            )
            if not filepath:
                return
            if not filepath.lower().endswith(".lol"):
                filepath += ".lol"

        try:
            with open(filepath, "w", encoding="utf-8") as file:
                file.write(self.editor.get("1.0", "end-1c"))
        except Exception as e:
            messagebox.showerror("Error Saving File", f"Could not save file:\n{e}")
            return

        self.current_file = filepath
        self.file_label.config(
            text=f"{os.path.basename(filepath)} (saved)", foreground="black"
        )

    def execute(self):
        # Runs the lexer, parser, and semantics on the editor contents, in that order.
        self.token_table.delete(*self.token_table.get_children())
        self.symbol_table.delete(*self.symbol_table.get_children())
        self.console.config(state=tk.NORMAL)
        self.console.delete("1.0", tk.END)
        self.console.config(state=tk.DISABLED)

        try:
            self._run_program(self.editor.get("1.0", "end-1c"))
        except Exception as error:
            # a bug in lexer.py, parser.py, or semantics.py, not a mistake in the LOLCODE program
            self.console_print(f"Internal error: {type(error).__name__}: {error}")

    def _run_program(self, source_code):
        # 1. Lexer: list of tokens, or LexError
        try:
            tokens = tokenize(source_code)
        except LexError as error:
            self.console_print(str(error))
            return

        for token in tokens:
            lexeme = r"\n" if token["type"] == "NEWLINE" else token["value"]
            self.token_table.insert(
                "",
                tk.END,
                values=(lexeme, token["type"], token["line"]),
            )

        # 2. Parser: builds the AST and catches specific syntax errors
        try:
            ast = parse(tokens)
        except SyntaxError as error:
            self.console_print(str(error))
            return

        # fallback for parser errors that do not have a specific message yet
        if not isinstance(ast, dict):
            self.console_print("Syntax error: the program does not follow LOLCODE syntax")
            return

        # 3. Semantics: runs the program and returns the symbol table, or raises RuntimeError.
        # semantics.py calls print() for VISIBLE and input() for GIMMEH; these send both to the console.
        semantics.print = self.console_print
        semantics.input = self.ask_input
        try:
            symbols = build_symbol_table(ast)
        except RuntimeError as error:
            self.console_print(str(error))
            return

        for name, entry in symbols.items():
            value = "" if entry["value"] is None else entry["value"]
            self.symbol_table.insert(
                "",
                tk.END,
                values=(name, value, entry["type"]),
            )

    def console_print(self, text=""):
        self.console.config(state=tk.NORMAL)
        self.console.insert(tk.END, f"{text}\n")
        self.console.see(tk.END)
        self.console.config(state=tk.DISABLED)
        self.console.update_idletasks()

    def ask_input(self, prompt=""):
        # Lets the user type after the existing console text, then waits for Enter
        self.console.config(state=tk.NORMAL)
        self.console.mark_set("input_start", "end-1c")
        self.console.mark_gravity("input_start", tk.LEFT)
        self.console.mark_set(tk.INSERT, tk.END)
        self.console.focus_set()

        self.waiting_for_input = True
        self.run_btn.config(state=tk.DISABLED)
        self.root.wait_variable(self.input_done)
        if self.closing:
            raise SystemExit
        self.run_btn.config(state=tk.NORMAL)
        self.waiting_for_input = False

        value = self.console.get("input_start", "end-1c")
        self.console.insert(tk.END, "\n")
        self.console.config(state=tk.DISABLED)
        return value

    def _console_key(self, event):
        if not self.waiting_for_input:
            return None

        if event.keysym in ("Return", "KP_Enter"):
            self.input_done.set(True)
            return "break"

        # keeps typing after the program's output so earlier lines cannot be edited
        if self.console.compare(tk.INSERT, "<", "input_start"):
            self.console.mark_set(tk.INSERT, tk.END)
        if event.keysym == "BackSpace" and self.console.compare(tk.INSERT, "<=", "input_start"):
            return "break"
        return None

    def _close(self):
        # also releases a GIMMEH that is still waiting, so the app can exit
        self.closing = True
        self.input_done.set(True)
        self.root.destroy()


if __name__ == "__main__":
    # Linux/Ubuntu users: if tkinter is missing, run `sudo apt-get install python3-tk`
    root = tk.Tk()
    app = LOLCodeIDE(root)
    root.mainloop()
