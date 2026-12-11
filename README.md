# LOLCODE Programming Language Interpreter

A desktop interpreter for the [LOLCODE programming language](https://www.lolcode.org/), implemented in Python with a Tkinter graphical interface. Write or open a `.lol` program, inspect its tokens and symbol table, and execute it in an interactive console.

Originally developed as a Group 5 project for **CMSC 124 — Design and Implementation of Programming Languages** at the University of the Philippines Los Baños (UPLB), First Semester AY 2026–2027. This repository is Sean Castillo's independent portfolio and development copy of the shared academic project, with the original Git history and contributor attribution preserved.

## Features

- **Lexical analysis:** regular-expression tokenization of keywords, identifiers, literals, comments and line boundaries.
- **Syntax analysis:** grammar validation, abstract syntax tree (AST) construction and contextual, line-aware syntax errors.
- **Semantic evaluation:** typed runtime values, variable declarations and assignments, the implicit `IT` variable, arithmetic, Boolean and comparison operators, type conversion and string concatenation.
- **Control flow:** `O RLY?` / `YA RLY` / `MEBBE` / `NO WAI`, switch/case, loops, functions and return values.
- **Interactive desktop interface:** source editor with line numbers, open/save for `.lol` files, token classifications, final variable values and types, and a console for `VISIBLE` output, `GIMMEH` input and errors.

The interpreter implements the course project's LOLCODE grammar. It is not a claim of complete language-standard conformance; for example, the current parser explicitly disallows nested `SMOOSH` and nested `ALL OF` / `ANY OF`.

## How it works

```mermaid
flowchart LR
    A["LOLCODE source"] --> B["Lexer<br/>Token stream"]
    B --> C["Parser<br/>Abstract syntax tree"]
    C --> D["Semantic evaluator<br/>Runtime values and state"]
    B --> E["Token view"]
    D --> F["Symbol table"]
    D --> G["Interactive console"]
```

The Tkinter interface coordinates the three interpreter stages. If a stage encounters an error, execution reports it rather than continuing through an invalid program.

## Quick start

**Requirements:** Python 3.10 or newer and Tkinter. The original group's setup guide reports testing on Python 3.14. No third-party pip packages are required.

Clone this independent repository:

```bash
git clone https://github.com/scxcaz/lolcode-programming-language-interpreter.git
cd lolcode-programming-language-interpreter
python gui.py
```

On Windows, `py gui.py` is an alternative. On macOS and Linux, use `python3 gui.py` if necessary. Alternatively, download the ZIP using GitHub's **Code → Download ZIP**, extract it and run the same command from the extracted directory.

### Installing Python and Tkinter

| Platform | Setup |
| --- | --- |
| Windows | Install [Python](https://www.python.org/downloads/windows/) with **Add python.exe to PATH** and the default Tcl/Tk and IDLE option. |
| macOS | Use the [official Python installer](https://www.python.org/downloads/macos/), which includes Tkinter, or install matching Python and Tk packages through Homebrew (e.g., `brew install python@3.13 python-tk@3.13`). |
| Ubuntu / Debian | Run `sudo apt update`, then `sudo apt install python3 python3-tk`. Ensure your Python version is at least 3.10. |

Verify Python and Tkinter before launching:

```bash
python --version
python -m tkinter
```

The second command should open a small Tk test window. Close it before running the interpreter. Use `python3` or `py` as appropriate.

## Try a program

Paste the following into the editor and select **Execute**.

```lolcode
HAI
  WAZZUP
    I HAS A num ITZ 10
  BUHBYE
  VISIBLE "HAI WORLD!"
  VISIBLE SUM OF num AN 5
KTHXBYE
```

Expected console output:

```text
HAI WORLD!
15
```

The token view shows the lexemes and their classifications; the symbol table shows the final runtime values, including `num` and the implicit `IT`.

### Using the interface

1. Choose **Open .lol File** or type/paste a program into the editor.
2. Select **Execute** to run lexical, syntactic and semantic analysis.
3. Inspect **Lexemes / Tokens**, **Symbol Table** and **Console**.
4. When a program reaches `GIMMEH`, enter the requested input in the console and press Enter.
5. Use **Save** or **Ctrl+S** to save the current program.

## Project structure

| File | Responsibility |
| --- | --- |
| [`gui.py`](gui.py) | Tkinter desktop interface and interpreter coordination. |
| [`lexer.py`](lexer.py) | Source tokenization and lexical errors. |
| [`parser.py`](parser.py) | Grammar checking, AST construction and syntax diagnostics. |
| [`semantics.py`](semantics.py) | Runtime evaluation, symbol table, type conversion and execution. |
| [`testparser.py`](testparser.py) | Standalone developer demonstration for tokens, AST and symbol table. |

Run the developer demonstration without launching the GUI:

```bash
python testparser.py
```

This script exercises the sample embedded in the file. It is a manual diagnostic/demo entry point, not an exhaustive automated test suite.

## Error handling and troubleshooting

The console reports lexical, syntax and semantic errors with line context where available. Examples include an invalid token, a missing `AN` or `MKAY`, and an undeclared variable.

| Symptom | Suggested action |
| --- | --- |
| `No module named 'tkinter'` | Install Tkinter using the platform instructions above. |
| Python command not found | Try `py` on Windows or `python3` on macOS/Linux; check the Python installation and PATH. |
| Import conflict with `parser` | Use Python 3.10+; older versions ship a standard-library module with the same name. |
| Program does not finish | Check for an unbounded LOLCODE loop or waiting console input. Close and restart the application if necessary. |

## Academic origin and contributions

**Original group project:** [jbelepano/cmsc124-lolcode-final-project](https://github.com/jbelepano/cmsc124-lolcode-final-project).

The interpreter is collaborative academic work, not a solely authored personal project. The migrated baseline is [`fad884b`](https://github.com/scxcaz/lolcode-programming-language-interpreter/commit/fad884b045f99a95324a48c22c93ecdb01095247); the original commit authors, dates and reachable history are preserved. This copy is independent of the group repository; subsequent personal changes belong to this repository.

### Sean Castillo — individual contributions

Selected original commits document my work on:

| Contribution | Commit evidence |
| --- | --- |
| Initial keyword matching, identifiers, comment handling and newline-sensitive tokenization | [`7cdf10e`](https://github.com/scxcaz/lolcode-programming-language-interpreter/commit/7cdf10e), [`1b15727`](https://github.com/scxcaz/lolcode-programming-language-interpreter/commit/1b15727), [`8dee3ff`](https://github.com/scxcaz/lolcode-programming-language-interpreter/commit/8dee3ff) |
| Parser foundation for declarations and arithmetic expressions | [`e2d2eb8`](https://github.com/scxcaz/lolcode-programming-language-interpreter/commit/e2d2eb8) |
| Substantial semantic-analysis implementation and test driver updates | [`0586ea0`](https://github.com/scxcaz/lolcode-programming-language-interpreter/commit/0586ea0) |
| MEBBE support and initial parser diagnostics | [`5a7c7c6`](https://github.com/scxcaz/lolcode-programming-language-interpreter/commit/5a7c7c6) |
| Review, local testing and integration of an AI-assisted comprehensive parser-diagnostics patch | [`dcd8aba`](https://github.com/scxcaz/lolcode-programming-language-interpreter/commit/dcd8aba) |

### Group credits

- [Sean Castillo (@scxcaz)](https://github.com/scxcaz): lexer and parser foundations, semantic evaluation, MEBBE and diagnostics integration.
- [@jbelepano](https://github.com/jbelepano): GUI, lexer refactoring and cleanup, integration and later fixes, including the original installation guide.
- [@Makiiyyy](https://github.com/Makiiyyy): parser development, debugging, initial semantic/symbol-table work and integration.

The original group shared implementation, testing and integration. ChatGPT assisted development and debugging; the comprehensive diagnostics patch was generated with ChatGPT Work and reviewed, tested and integrated by Sean. This README does not claim sole authorship of the group code or independent verification of every historical test.

## Repository scope

This is a portfolio and personal development copy of the original university project. It retains the academic provenance and group credits. See the commit history for specific changes and authorship. No new software license is asserted here.
