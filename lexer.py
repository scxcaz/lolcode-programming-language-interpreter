import re

class LexError(ValueError):
    def __init__(self, message: str, line: int, column: int, lexeme: str = "") -> None:
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column
        self.lexeme = lexeme

    def __str__(self) -> str:
        suffix = f" near {self.lexeme!r}" if self.lexeme else ""
        return f"Lexical error at line {self.line}, column {self.column}: {self.message}{suffix}"


# Longest and more specific forms come first. Word boundaries prevent a keyword from consuming the prefix of a longer identifier
TOKEN_SPECS = [
    ("YARN Literal", r'^(?:"[^"“”\r\n]*"|“[^"“”\r\n]*”)'),
    ("NUMBAR Literal", r"^-?[0-9]+\.[0-9]+\b"),
    ("NUMBR Literal", r"^-?[0-9]+\b"),
    ("TROOF Literal", r"^(?:WIN|FAIL)\b"),
    ("TYPE Literal", r"^(?:NOOB|NUMBR|NUMBAR|YARN|TROOF)\b"),
    ("HAI", r"^HAI\b"),
    ("KTHXBYE", r"^KTHXBYE\b"),
    ("WAZZUP", r"^WAZZUP\b"),
    ("BUHBYE", r"^BUHBYE\b"),
    ("BTW", r"^BTW\b"),
    ("OBTW", r"^OBTW\b"),
    ("TLDR", r"^TLDR\b"),
    ("I HAS A", r"^I HAS A\b"),
    ("ITZ", r"^ITZ\b"),
    ("IS NOW A", r"^IS NOW A\b"),
    ("SUM OF", r"^SUM OF\b"),
    ("DIFF OF", r"^DIFF OF\b"),
    ("PRODUKT OF", r"^PRODUKT OF\b"),
    ("QUOSHUNT OF", r"^QUOSHUNT OF\b"),
    ("MOD OF", r"^MOD OF\b"),
    ("BIGGR OF", r"^BIGGR OF\b"),
    ("SMALLR OF", r"^SMALLR OF\b"),
    ("BOTH OF", r"^BOTH OF\b"),
    ("EITHER OF", r"^EITHER OF\b"),
    ("WON OF", r"^WON OF\b"),
    ("BOTH SAEM", r"^BOTH SAEM\b"),
    ("DIFFRINT", r"^DIFFRINT\b"),
    ("ANY OF", r"^ANY OF\b"),
    ("ALL OF", r"^ALL OF\b"),
    ("SMOOSH", r"^SMOOSH\b"),
    ("MAEK", r"^MAEK\b"),
    ("VISIBLE", r"^VISIBLE\b"),
    ("GIMMEH", r"^GIMMEH\b"),
    ("O RLY?", r"^O RLY\?(?![A-Za-z0-9_])"),
    ("YA RLY", r"^YA RLY\b"),
    ("MEBBE", r"^MEBBE\b"),
    ("NO WAI", r"^NO WAI\b"),
    ("WTF?", r"^WTF\?(?![A-Za-z0-9_])"),
    ("OMGWTF", r"^OMGWTF\b"),
    ("OMG", r"^OMG\b"),
    ("OIC", r"^OIC\b"),
    ("IM IN YR", r"^IM IN YR\b"),
    ("IM OUTTA YR", r"^IM OUTTA YR\b"),
    ("UPPIN", r"^UPPIN\b"),
    ("NERFIN", r"^NERFIN\b"),
    ("TIL", r"^TIL\b"),
    ("WILE", r"^WILE\b"),
    ("HOW IZ I", r"^HOW IZ I\b"),
    ("IF U SAY SO", r"^IF U SAY SO\b"),
    ("FOUND YR", r"^FOUND YR\b"),
    ("I IZ", r"^I IZ\b"),
    ("GTFO", r"^GTFO\b"),
    ("MKAY", r"^MKAY\b"),
    ("AN", r"^AN\b"),
    ("R", r"^R\b"),
    ("NOT", r"^NOT\b"),
    ("A", r"^A\b"),
    ("YR", r"^YR\b"),
    ("PLUS", r"^\+"),
]

IDENTIFIER_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_]*")


def _token(token_type: str, value: str, line: int) -> dict[str, object]:
    return {"type": token_type, "value": value, "line": line}


def _comment_tail_is_valid(tail: str) -> bool:
    tail = tail.strip()
    return not tail or re.match(r"^BTW\b", tail) is not None


def tokenize(source_code: str) -> list[dict[str, object]]:
    # Return token dictionaries; malformed source raises :class:`LexError`
    tokens: list[dict[str, object]] = []
    in_multiline_comment = False
    comment_start_line = 0
    inside_program = False          # checks if inside hai or kthnxbye (for comments sake)

    for line_number, raw_line in enumerate(source_code.splitlines(), start=1):
        indent = len(raw_line) - len(raw_line.lstrip())
        line = raw_line.lstrip()
        column = indent + 1

        if in_multiline_comment:
            close = re.match(r"^TLDR\b", line)
            if close:
                tail = line[close.end():]
                if not _comment_tail_is_valid(tail):
                    raise LexError("TLDR must be on its own line", line_number, column + close.end(), tail.strip())
                tokens.append(_token("TLDR", close.group(0), line_number))
                if tail.strip():
                    tokens.append(_token("BTW", "BTW", line_number))
                in_multiline_comment = False
            tokens.append(_token("NEWLINE", "\n", line_number))
            continue

        opening = re.match(r"^OBTW\b", line)
        if opening:
            if not inside_program:
                raise LexError("Comments are not allowed outside HAI and KTHNXBYE", line_number, column, "OBTW")
            same_line_close = re.search(r"\bTLDR\b", line[opening.end():])
            if same_line_close:
                raise LexError(
                    "TLDR must be on its own line",
                    line_number,
                    column + opening.end() + same_line_close.start(),
                    "TLDR",
                )
            tokens.append(_token("OBTW", opening.group(0), line_number))
            in_multiline_comment = True
            comment_start_line = line_number
            tokens.append(_token("NEWLINE", "\n", line_number))
            continue

        while line:
            stripped = line.lstrip()
            column += len(line) - len(stripped)
            line = stripped
            if not line:
                break

            btw = re.match(r"^BTW\b", line)
            if btw:
                if not inside_program:
                    raise LexError("Comments are not allowed outside HAI and KTHNXBYE", line_number, column, "BTW")
                tokens.append(_token("BTW", btw.group(0), line_number))
                break
            if re.match(r"^OBTW\b", line):
                raise LexError("OBTW must be on its own line", line_number, column, "OBTW")
            if re.match(r"^TLDR\b", line):
                raise LexError("TLDR without a matching OBTW", line_number, column, "TLDR")

            matched = False
            for token_type, pattern in TOKEN_SPECS:
                match = re.match(pattern, line)
                if match:
                    lexeme = match.group(0)
                    if token_type == "HAI":
                        inside_program = True
                    elif token_type == "KTHNXBYE":
                        inside_program = False
                    tokens.append(_token(token_type, lexeme, line_number))
                    line = line[len(lexeme):]
                    column += len(lexeme)
                    matched = True
                    break
            if matched:
                continue

            identifier = IDENTIFIER_PATTERN.match(line)
            if identifier:
                lexeme = identifier.group(0)
                after_name = line[len(lexeme):]
                if after_name and not (after_name[0].isspace() or after_name[0] == "+"):
                    raise LexError(
                        f"invalid character {after_name[0]!r} in identifier",
                        line_number,
                        column + len(lexeme),
                        line.split()[0],
                    )
                tokens.append(_token("IDENTIFIER", lexeme, line_number))
                line = after_name
                column += len(lexeme)
                continue

            snippet = line[:24]
            if line[0] in '"“”':
                raise LexError("unclosed or mismatched quotes in YARN literal", line_number, column, snippet)
            raise LexError("unrecognized lexeme", line_number, column, snippet)

        tokens.append(_token("NEWLINE", "\n", line_number))

    if in_multiline_comment:
        raise LexError("unterminated OBTW comment", comment_start_line, 1, "OBTW")

    return tokens
