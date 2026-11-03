from interpreter import tokenize


def parse_literal(tokens, token_index):
    if token_index >= len(tokens):
        return None

    literal_types = [
        "NUMBR Literal",
        "NUMBAR Literal",
        "YARN Literal",
        "TROOF Literal"
    ]

    if tokens[token_index]["type"] in literal_types:
        return token_index + 1

    return None


def parse_expression(tokens, token_index):
    if token_index >= len(tokens):
        return None

    # expression can be a literal
    new_index = parse_literal(tokens, token_index)

    if new_index is not None:
        return new_index

    # expression can be a variable
    if tokens[token_index]["type"] == "IDENTIFIER":
        return token_index + 1
    
    # expression can be a binary arithmetic operation
    arithmetic_operators = [
        "SUM OF",
        "DIFF OF",
        "PRODUKT OF",
        "QUOSHUNT OF",
        "MOD OF",
        "BIGGR OF",
        "SMALLR OF"
    ]

    if tokens[token_index]["type"] in arithmetic_operators:
        token_index += 1

        # first operand
        token_index = parse_expression(tokens, token_index)

        if token_index is None:
            return None

        # operands must be separated by AN
        if token_index >= len(tokens) or tokens[token_index]["type"] != "AN":
            return None

        token_index += 1

        # second operand
        token_index = parse_expression(tokens, token_index)

        if token_index is None:
            return None

        return token_index

    return None


def parse_declaration(tokens, token_index):
    # declaration must start with I HAS A
    if token_index >= len(tokens) or tokens[token_index]["type"] != "I HAS A":
        return None

    token_index += 1

    # I HAS A must be followed by an identifier
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None

    token_index += 1

    # declaration without an initial value
    if token_index >= len(tokens) or tokens[token_index]["type"] != "ITZ":
        return token_index

    # declaration with ITZ must be followed by a value
    token_index += 1

    new_index = parse_expression(tokens, token_index)

    if new_index is None:
        return None

    return new_index


def parse_wazzup(tokens, token_index):
    if token_index >= len(tokens):
        return None
    
    # WAZZUP block is optional
    if tokens[token_index]["type"] != "WAZZUP":
        return token_index

    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        return None

    # skips newlines inside the declaration section
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # parses declarations until BUHBYE is reached
    while token_index < len(tokens) and tokens[token_index]["type"] != "BUHBYE":
        new_index = parse_declaration(tokens, token_index)

        if new_index is None:
            return None

        token_index = new_index

        # each declaration must end with a newline
        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            return None

        # skips possible additional newlines between declarations
        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1

    # WAZZUP block must end with BUHBYE
    if token_index >= len(tokens) or tokens[token_index]["type"] != "BUHBYE":
        return None

    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        return None

    # skips possible additional newlines after BUHBYE
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    return token_index


def parse(tokens):
    token_index = 0
    
    if len(tokens) == 0:
        return False
    
    # main program must start with HAI
    if tokens[token_index]["type"] != "HAI":
        return False

    token_index += 1
    
    if token_index >= len(tokens):
        return False

    if tokens[token_index]["type"] != "NEWLINE":
        return False
    
    # skips additional newlines after HAI
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1
    
    # variable declarations    
    token_index = parse_wazzup(tokens, token_index)

    if token_index is None:
        return False

    # reached the end without finding KTHXBYE
    if token_index >= len(tokens):
        return False

    if tokens[token_index]["type"] != "KTHXBYE":
        return False

    token_index += 1

    # skips possible newlines after KTHXBYE
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # valid only if there are no other tokens after KTHXBYE
    if token_index == len(tokens):
        return True
    
    return False



#-------- 

# <smoosh_list> ::= <expression> AN <smoosh_list> | <expression> AN <expression>

def parse_smoosh_list(tokens, token_index):
    token_index = parse_expression(tokens, token_index)
    if token_index is None:
        return None

    if token_index >= len(tokens) or tokens[token_index]["type"] != "AN":
        return None
    token_index += 1

    token_index = parse_expression(tokens, token_index)
    if token_index is None:
        return None

    while token_index < len(tokens) and tokens[token_index]["type"] == "AN":
        token_index += 1
        token_index = parse_expression(tokens, token_index)
        if token_index is None:
            return None

    return token_index


# boolean expression and bool list (for ALL OF & ANY OF)

def parse_bool_list(tokens, token_index):
    token_index = parse_expression(tokens, token_index)
    if token_index is None:
        return None

    if token_index >= len(tokens) or tokens[token_index]["type"] != "AN":
        return None
    token_index += 1

    token_index = parse_expression(tokens, token_index)
    if token_index is None:
        return None

    while token_index < len(tokens) and tokens[token_index]["type"] == "AN":
        token_index += 1
        token_index = parse_expression(tokens, token_index)
        if token_index is None:
            return None

    return token_index


def parse_boolean_expr(tokens, token_index):
    if token_index >= len(tokens):
        return None

    t_type = tokens[token_index]["type"]

    if t_type in ("BOTH OF", "EITHER OF", "WON OF"):
        token_index += 1
        token_index = parse_expression(tokens, token_index)
        if token_index is None or token_index >= len(tokens) or tokens[token_index]["type"] != "AN":
            return None
        token_index += 1
        return parse_expression(tokens, token_index)

    elif t_type == "NOT":
        token_index += 1
        return parse_expression(tokens, token_index)

    elif t_type in ("ALL OF", "ANY OF"):
        token_index += 1
        token_index = parse_bool_list(tokens, token_index)
        if token_index is None or token_index >= len(tokens) or tokens[token_index]["type"] != "MKAY":
            return None
        return token_index + 1

    return None


