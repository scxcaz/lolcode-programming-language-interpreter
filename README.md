# cmsc124-lolcode-final-project

An interpreter for the LOLCODE programming language, written in Python, with a desktop GUI.
It reads a `.lol` program, shows its lexemes and symbol table, and runs it in a built-in console.

## Requirements

| Dependency | Version | Notes |
|---|---|---|
| Python | 3.10 or newer | Tested on Python 3.14. Avoid Python 3.9 and older: they include a standard module named `parser` that can be loaded instead of this project's `parser.py`. |
| Tkinter | comes with Python | The GUI toolkit. Included with the python.org installers for Windows and macOS; on Linux it is a separate package (see below). |

No `pip` packages are needed. Everything else the project uses (`re`, `os`, `tkinter`) is part of the Python standard library.

## Installing the dependencies

### Windows

1. Download the latest Python 3 installer from <https://www.python.org/downloads/windows/>.
2. Run it and tick **"Add python.exe to PATH"** on the first screen.
3. Keep the default options. They include **"tcl/tk and IDLE"**, which is Tkinter.

### macOS

Download and run the latest Python 3 installer from <https://www.python.org/downloads/macos/>. It includes Tkinter.

If you use Homebrew instead, install Python and its Tk support (replace `3.13` with the version you installed):

```bash
brew install python@3.13 python-tk@3.13
```

### Linux

Tkinter is usually a separate package.

Ubuntu / Debian:

```bash
sudo apt update
sudo apt install python3 python3-tk
```

The first command should print `Python 3.10` or newer. The second should open a small test window; close it when it appears.
On macOS and Linux, use `python3` instead of `python` if `python` is not found.

## Getting the code

Clone the repository with Git:

```bash
git clone https://github.com/jbelepano/cmsc124-lolcode-final-project.git
cd cmsc124-lolcode-final-project
```

Or download the ZIP from GitHub (**Code → Download ZIP**), extract it, and open a terminal in the extracted folder.

## Running the interpreter

From inside the project folder:

```bash
python gui.py
```

On macOS and Linux, use `python3 gui.py`. On Windows, `py gui.py` also works if `python` is not on your PATH.

## Using the GUI

1. **Open .lol File**: load a LOLCODE program. Only `.lol` files are accepted. You can also type or paste code straight into the **LOLCode Editor**.
2. **▶ Execute**: runs the program through the lexer, parser, and semantic analyzer, in that order.
3. Results appear in three panes:
   - **Lexemes / Tokens**: every lexeme with its classification and line number.
   - **Symbol Table**: every variable, plus the implicit `IT`, with its final value and type.
   - **Console**: output from `VISIBLE`, and any error.
4. **GIMMEH input**: when the program reaches `GIMMEH`, click the console, type your input, and press **Enter**. The program continues after that.
5. **Save** (or **Ctrl+S**): saves the editor contents to the open file, or asks for a new `.lol` file name.

Errors are printed in the console with a line number, and say which stage found them:

- `Lexical error at line …`: a character or word that is not valid LOLCODE, such as an unclosed string.
- `Syntax error at line …`: valid words in the wrong order, such as a missing `AN` or `MKAY`.
- `Semantic error at line …`: a problem while running, such as an undeclared variable or `SUM OF "abc" AN 1`.

## Project structure

| File | What it does |
|---|---|
| `gui.py` | The Tkinter window. Run this file to start the interpreter. |
| `lexer.py` | Lexical analyzer: turns source code into tokens. |
| `parser.py` | Syntax analyzer: checks the grammar and builds the abstract syntax tree. |
| `semantics.py` | Semantic analyzer and evaluator: runs the tree, does typecasting, and builds the symbol table. |
| `testparser.py` | Developer script that prints the tokens, syntax tree, and symbol table for the sample program inside it, without the GUI. Run with `python testparser.py`. |

## Troubleshooting

- **`ModuleNotFoundError: No module named 'tkinter'`**: Tkinter is not installed. On Linux, install `python3-tk` (see above). On Windows, re-run the Python installer, choose **Modify**, and tick **tcl/tk and IDLE**.
- **`'python' is not recognized…`** (Windows): use `py gui.py`, or re-install Python with **"Add python.exe to PATH"** ticked.
- **`ImportError: cannot import name 'parse' from 'parser'`**: your Python is probably 3.9 or older. Install Python 3.10 or newer.
- **The window stops responding**: the LOLCODE program is probably in an infinite loop (for example, a loop with no `TIL`/`WILE` condition and no `GTFO`). Close the window and fix the loop.
