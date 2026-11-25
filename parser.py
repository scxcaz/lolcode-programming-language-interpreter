from lexer import tokenize

# raises a syntax error with the line number if available
def syntax_error(tokens, token_index, message):
    if tokens:
        line = tokens[min(token_index, len(tokens) - 1)]["line"]
        raise SyntaxError(f"Syntax error at line {line}: {message}")

    raise SyntaxError(f"Syntax error: {message}")

def parse_literal(tokens, token_index):
    if token_index >= len(tokens):
        return None, None

    # gets specific token line
    # gets the type of said token
    tok = tokens[token_index]
    t_type = tok["type"]

    # return a dictionary with every needed detail

    if t_type == "NUMBR Literal":
        return {"node_type": "Literal", "data_type": "NUMBR", "value": int(tok["value"])}, token_index + 1
    elif t_type == "NUMBAR Literal":
        return {"node_type": "Literal", "data_type": "NUMBAR", "value": float(tok["value"])}, token_index + 1
    elif t_type == "YARN Literal":                                            # [1:-1] to remove starting and ending quotes
        return {"node_type": "Literal", "data_type": "YARN", "value": tok["value"][1:-1]}, token_index + 1
    elif t_type == "TROOF Literal":
        return {"node_type": "Literal", "data_type": "TROOF", "value": tok["value"]}, token_index + 1

    return None, None


def parse_expression(tokens, token_index):
    if token_index >= len(tokens):
        return None, None

    tok = tokens[token_index]
    t_type = tok["type"]

    # expression can be a literal
    lit_node, new_index = parse_literal(tokens, token_index)

    if lit_node is not None:
        return lit_node, new_index

    # expression can be a variable
    if t_type == "IDENTIFIER":
        node = {"node_type":"Variable", "name": tok["value"], "line":tok["line"]}
        return node, token_index + 1
    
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

    if t_type in arithmetic_operators:
        op = t_type
        token_index += 1

        # first operand / left node
        left_node, token_index = parse_required_expression(
            tokens, token_index, f"expected first operand after {op}"
        )

        # operands must be separated by AN
        if token_index >= len(tokens) or tokens[token_index]["type"] != "AN":
            syntax_error(tokens, token_index, "expected AN between operands")

        token_index += 1

        # second operand
        right_node, token_index = parse_required_expression(
            tokens, token_index, f"expected second operand after AN in {op}"
        )

        # return a node of the expression having ( left, op, right )
        node = {
            "node_type": "BinaryOp",
            "op": op,
            "left": left_node,
            "right": right_node,
            "line": tok["line"]
        }

        return node, token_index
    # in <op_expr> , it can also be a concat, boolean, comparison, or typcast

    t_type = tokens[token_index]["type"]

    # for concat
    if t_type == "SMOOSH":
        return parse_smoosh_list(tokens, token_index + 1)

    # for boolean
    if t_type in ("BOTH OF", "EITHER OF", "WON OF", "NOT", "ALL OF", "ANY OF"):
        return parse_boolean_expr(tokens, token_index)

    # for comparison
    if t_type in ("BOTH SAEM", "DIFFRINT"):
        return parse_comparison_expr(tokens, token_index)

    # for typecast
    if t_type == "MAEK":
        return parse_typecast_expr(tokens, token_index)

    # function calls
    if t_type == "I IZ":
        return parse_function_call(tokens, token_index)

    
    return None, None


def parse_required_expression(tokens, token_index, message):
    node, new_index = parse_expression(tokens, token_index)
    if node is None:
        syntax_error(tokens, token_index, message)
    return node, new_index


def parse_declaration(tokens, token_index):
    # declaration must start with I HAS A
    if token_index >= len(tokens) or tokens[token_index]["type"] != "I HAS A":
        return None, None
    line = tokens[token_index]["line"]
    token_index += 1

    # I HAS A must be followed by an identifier
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        syntax_error(tokens, token_index, "expected identifier after I HAS A")
    var_name = tokens[token_index]["value"]
    token_index += 1

    # declaration without an initial value
    if token_index >= len(tokens) or tokens[token_index]["type"] != "ITZ":
        return {"node_type":"VarDecl", "name":var_name, "value": None, "line":line}, token_index

    # declaration with ITZ must be followed by a value
    token_index += 1

    expr_node, new_index = parse_required_expression(
        tokens, token_index, "expected expression after ITZ"
    )

    return {"node_type":"VarDecl", "name": var_name, "value":expr_node, "line":line}, new_index


def parse_wazzup(tokens, token_index):
    declarations = []

    # WAZZUP block is optional
    if token_index >= len(tokens) or tokens[token_index]["type"] != "WAZZUP":
        return declarations, token_index

    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        syntax_error(tokens, token_index, "expected a line break after WAZZUP")

    # skips newlines inside the declaration section
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # parses declarations until BUHBYE is reached
    while token_index < len(tokens) and tokens[token_index]["type"] != "BUHBYE":
        decl_node, new_index = parse_declaration(tokens, token_index)

        if decl_node is None:
            if tokens[token_index]["type"] == "KTHXBYE":
                syntax_error(tokens, token_index, "expected BUHBYE to close WAZZUP")
            syntax_error(tokens, token_index, "expected I HAS A or BUHBYE in WAZZUP")

        declarations.append(decl_node)
        token_index = new_index

        # each declaration must end with a newline
        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            syntax_error(tokens, token_index, "expected a line break after variable declaration")

        # skips possible additional newlines between declarations
        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1

    # WAZZUP block must end with BUHBYE
    if token_index >= len(tokens) or tokens[token_index]["type"] != "BUHBYE":
        syntax_error(tokens, token_index, "expected BUHBYE to close WAZZUP")

    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        syntax_error(tokens, token_index, "expected a line break after BUHBYE")

    # skips possible additional newlines after BUHBYE
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    return declarations, token_index

def parse_function_list(tokens, token_index):
    functions = []

    while token_index < len(tokens) and tokens[token_index]["type"] == "HOW IZ I":
        func_node, token_index = parse_function_def(tokens, token_index)
        if func_node is None:
            return None, None
        functions.append(func_node)

        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            syntax_error(tokens, token_index, "expected a line break after IF U SAY SO")
        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1

    return functions, token_index

# comments
# BTW, OBTW, and TLDR are not statements, so they are removed before parsing
def remove_comments(tokens):
    filtered_tokens = []

    for tok in tokens:
        # skips the comment keyword, the NEWLINE after it is kept
        if tok["type"] in ("BTW", "OBTW", "TLDR"):
            continue

        filtered_tokens.append(tok)

    return filtered_tokens

def parse(tokens):
    # comments are ignored by the parser
    tokens = remove_comments(tokens)
    token_index = 0
    
    # Skip any leading newlines before HAI 
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # check for possible functions before the program
    functions_before, token_index = parse_function_list(tokens, token_index)
    if functions_before is None:
        return None

    # main program must start with HAI
    if token_index >= len(tokens) or tokens[token_index]["type"] != "HAI":
        syntax_error(tokens, token_index, "expected HAI to start the program")

    token_index += 1
    
    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        syntax_error(tokens, token_index, "expected a line break after HAI")
    
    # skips additional newlines after HAI
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1
    
    # variable declarations    
    declarations_list, token_index = parse_wazzup(tokens, token_index)

    statements_list, token_index = parse_statement_list(tokens, token_index, stop_tokens={"KTHXBYE"})
    if statements_list is None:
        return None
    
    # reached the end without finding KTHXBYE
    if token_index >= len(tokens) or tokens[token_index]["type"] != "KTHXBYE":
        syntax_error(tokens, token_index, "expected KTHXBYE to end the program")

    token_index += 1

    # skips possible newlines after KTHXBYE
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # check for possible functions after the program
    functions_after, token_index = parse_function_list(tokens, token_index)
    if functions_after is None:
        return None

    
    # valid only if there are no other tokens after KTHXBYE
    if token_index == len(tokens):
        return {
            "node_type": "Program",
            "declarations": declarations_list,
            "statements": statements_list,
            "functions": functions_before + functions_after
        }
    
    syntax_error(tokens, token_index, "expected a function definition or end of file after KTHXBYE")



#-------- 
# <print> ::= VISIBLE <output_list>
# <output_list> ::= <expression> + <output_list> | <expression>
def parse_print(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "VISIBLE":
        return None, None
    line = tokens[token_index]["line"]
    token_index += 1

    first_expr, token_index = parse_required_expression(
        tokens, token_index, "expected expression after VISIBLE"
    )

    expressions = [first_expr]

    while token_index < len(tokens) and tokens[token_index]["type"] == "PLUS":
        token_index += 1  

        next_expr, token_index = parse_required_expression(
            tokens, token_index, "expected expression after + in VISIBLE"
        )
        expressions.append(next_expr)

    return {
        "node_type": "PrintStmt",
        "expressions": expressions,
        "line": line
    }, token_index


# <input_stmt> ::= GIMMEH <variable>
def parse_input_stmt(tokens, token_index):

    if token_index >= len(tokens) or tokens[token_index]["type"] != "GIMMEH":
        return None, None
    line = tokens[token_index]["line"]
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        syntax_error(tokens, token_index, "expected identifier after GIMMEH")
    var_name = tokens[token_index]["value"]
    token_index += 1

    return {"node_type" : "InputStmt",
            "name": var_name,
            "line": line    
        },token_index


# <statement_list> ::= <statement> <linebreak> <statement_list> | e
def parse_statement_list(tokens, token_index, stop_tokens):     # stop tokens = closing keyword (KTHNXBYE, OIC, etc.)
    statements = []
    while token_index < len(tokens):
        t_type = tokens[token_index]["type"]
        if t_type in stop_tokens:
            return statements, token_index

        # let the block report its missing closing keyword
        if "KTHXBYE" not in stop_tokens and t_type in ("KTHXBYE", "OIC", "IM OUTTA YR", "IF U SAY SO"):
            return statements, token_index

        stmt_node, token_index = parse_statement(tokens, token_index)
        if stmt_node is None:
            return None, None

        statements.append(stmt_node)

        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            if t_type == "GTFO":
                syntax_error(tokens, token_index, "expected a line break after GTFO")
            syntax_error(tokens, token_index, "expected a line break after statement")
        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1

    return statements, token_index


# <statement> ::= <print> | <assignment_stmt> | <if_then_stmt> | <switch_case_stmt> | <loop_stmt> | <function_call> | <return_stmt>


def parse_statement(tokens, token_index):
    if token_index >= len(tokens):
        return None, None

    t_type = tokens[token_index]["type"]

    # Print
    if t_type == "VISIBLE":
        return parse_print(tokens, token_index)

    # Input
    elif t_type == "GIMMEH":
        return parse_input_stmt(tokens, token_index)

    # Switch-Case
    elif t_type == "WTF?":
        return parse_switch_case_stmt(tokens, token_index)

    # Loop
    elif t_type == "IM IN YR":
        return parse_loop_stmt(tokens, token_index)

    # Return
    elif t_type in ("FOUND YR", "GTFO"):
        return parse_return_stmt(tokens, token_index)

    # Assignment or Typecast
    elif t_type == "IDENTIFIER" and token_index + 1 < len(tokens) and tokens[token_index + 1]["type"] in ("R", "IS NOW A"):
        if tokens[token_index + 1]["type"] == "R":
            return parse_assignment_stmt(tokens, token_index)
        else:
            return parse_typecast_stmt(tokens, token_index)

    elif t_type == "HOW IZ I":
        return parse_function_def(tokens, token_index)

    # Catch-all for expressions, function calls, or if-then statements
    else:
        # If it's an expression that precedes O RLY?
        expr_node, expr_index = parse_expression(tokens, token_index)
        if expr_index is None:
            if t_type == "O RLY?":
                syntax_error(tokens, token_index, "expected a condition expression before O RLY?")
            if t_type == "I HAS A":
                syntax_error(tokens, token_index, "I HAS A must be inside WAZZUP")
            if t_type in ("R", "IS NOW A"):
                syntax_error(tokens, token_index, f"expected identifier before {t_type}")
            if t_type in ("HAI", "WAZZUP", "BUHBYE", "YA RLY", "MEBBE", "NO WAI",
                          "OMG", "OMGWTF", "OIC", "IM OUTTA YR", "IF U SAY SO"):
                syntax_error(tokens, token_index, f"unexpected {t_type} here")
            return None, None
        
        lookahead = expr_index
        while lookahead < len(tokens) and tokens[lookahead]["type"] == "NEWLINE":
            lookahead += 1

        if lookahead < len(tokens) and tokens[lookahead]["type"] == "O RLY?":
            return parse_if_then_stmt(tokens, expr_index, condition_expr=expr_node)
            
        return {
            "node_type":"ExprStmt",
            "expr":expr_node
        },expr_index



# <smoosh_list> ::= <expression> AN <smoosh_list> | <expression> AN <expression>

def parse_smoosh_list(tokens, token_index):
    # SMOOSH cannot be nested
    if token_index < len(tokens) and tokens[token_index]["type"] == "SMOOSH":
        syntax_error(
            tokens,
            token_index,
            "SMOOSH cannot be nested"
        )

    # parse the first expression
    first_expr, token_index = parse_required_expression(
        tokens, token_index, "expected first expression after SMOOSH"
    )

    # operands should be separated by AN
    if token_index >= len(tokens) or tokens[token_index]["type"] != "AN":
        syntax_error(tokens, token_index, "expected AN between operands in SMOOSH")
    token_index += 1

    # SMOOSH cannot be nested as the second operand
    if token_index < len(tokens) and tokens[token_index]["type"] == "SMOOSH":
        syntax_error(
            tokens,
            token_index,
            "SMOOSH cannot be nested"
        )

    # parse the second expression
    second_expr, token_index = parse_required_expression(
        tokens, token_index, "expected second expression after AN in SMOOSH"
    )

    operands = [first_expr, second_expr]

    # parse additional operands if there are more
    # stops at "AN YR": that belongs to the function call's next argument, not to SMOOSH
    while (token_index < len(tokens) and tokens[token_index]["type"] == "AN"
           and not (token_index + 1 < len(tokens) and tokens[token_index + 1]["type"] == "YR")):
        token_index += 1

        # SMOOSH cannot be nested as another operand
        if token_index < len(tokens) and tokens[token_index]["type"] == "SMOOSH":
            syntax_error(
                tokens,
                token_index,
                "SMOOSH cannot be nested"
            )

        next_expr, token_index = parse_required_expression(
            tokens, token_index, "expected expression after AN in SMOOSH"
        )

        operands.append(next_expr)

    return {
        "node_type": "SmooshOp",
        "op": "SMOOSH",
        "operands": operands
    }, token_index


# boolean expression and bool list (for ALL OF & ANY OF)
def parse_bool_list(tokens, token_index, op):
    # ALL OF and ANY OF cannot be nested
    if token_index < len(tokens) and tokens[token_index]["type"] in ("ALL OF", "ANY OF"):
        syntax_error(
            tokens,
            token_index,
            "ALL OF and ANY OF cannot be nested"
        )

    # parse the first boolean expression
    first_expr, token_index = parse_required_expression(
        tokens, token_index, f"expected first operand after {op}"
    )

    # operands should be separated by AN
    if token_index >= len(tokens) or tokens[token_index]["type"] != "AN":
        syntax_error(tokens, token_index, f"expected AN between operands in {op}")
    token_index += 1

    # ALL OF and ANY OF cannot be nested as the second operand
    if token_index < len(tokens) and tokens[token_index]["type"] in ("ALL OF", "ANY OF"):
        syntax_error(
            tokens,
            token_index,
            "ALL OF and ANY OF cannot be nested"
        )

    # parse the second boolean expression
    second_expr, token_index = parse_required_expression(
        tokens, token_index, f"expected second operand after AN in {op}"
    )

    operands = [first_expr, second_expr]

    # parse additional operands if there are more
    while token_index < len(tokens) and tokens[token_index]["type"] == "AN":
        token_index += 1

        # ALL OF and ANY OF cannot be nested as another operand
        if token_index < len(tokens) and tokens[token_index]["type"] in ("ALL OF", "ANY OF"):
            syntax_error(
                tokens,
                token_index,
                "ALL OF and ANY OF cannot be nested"
            )

        next_expr, token_index = parse_required_expression(
            tokens, token_index, f"expected operand after AN in {op}"
        )

        operands.append(next_expr)

    return operands, token_index


def parse_boolean_expr(tokens, token_index):
    if token_index >= len(tokens):
        return None, None
    tok = tokens[token_index]
    t_type = tok["type"]

    if t_type in ("BOTH OF", "EITHER OF", "WON OF"):
        token_index += 1
        left_node, token_index = parse_required_expression(
            tokens, token_index, f"expected first operand after {t_type}"
        )
        if token_index >= len(tokens) or tokens[token_index]["type"] != "AN":
            syntax_error(tokens, token_index, f"expected AN between operands in {t_type}")
        token_index += 1

        right_node, token_index = parse_required_expression(
            tokens, token_index, f"expected second operand after AN in {t_type}"
        )

        return {
            "node_type" : "BinaryOp",
            "op": t_type,
            "left": left_node,
            "right": right_node,
            "line": tok["line"]
        }, token_index

    elif t_type == "NOT":
        token_index += 1
        operand_node, token_index = parse_required_expression(
            tokens, token_index, "expected operand after NOT"
        )
        return {
            "node_type": "UnaryOp",
            "op": "NOT",
            "operand": operand_node,
            "line": tok["line"]
        }, token_index

    elif t_type in ("ALL OF", "ANY OF"):
        token_index += 1
        operands, token_index = parse_bool_list(tokens, token_index, t_type)
        if token_index >= len(tokens) or tokens[token_index]["type"] != "MKAY":
            if token_index < len(tokens) and tokens[token_index]["type"] != "NEWLINE":
                syntax_error(tokens, token_index, f"expected AN or MKAY after {t_type} operand")
            syntax_error(tokens, token_index, f"expected MKAY to close {t_type}")
        return {
            "node_type": "Any/AllOP",
            "op": t_type,
            "operands": operands,
            "line": tok["line"]
        }, token_index + 1

    return None, None


#<comparison_expr> ::= BOTH SAEM <expression> AN <expression> | DIFFRINT <expression> AN <expression>
def parse_comparison_expr(tokens, token_index):
    if token_index >= len(tokens):
        return None, None
    tok = tokens[token_index]
    t_type = tok["type"]

    if t_type in ("BOTH SAEM", "DIFFRINT"):
        token_index += 1
        left_node, token_index = parse_required_expression(
            tokens, token_index, f"expected first operand after {t_type}"
        )

        if token_index >= len(tokens) or tokens[token_index]["type"] != "AN":
            syntax_error(tokens, token_index, f"expected AN between operands in {t_type}")
        
        token_index += 1

        right_node, token_index = parse_required_expression(
            tokens, token_index, f"expected second operand after AN in {t_type}"
        )
        
        return {
            "node_type": "BinaryOp",
            "op": t_type,
            "left": left_node,
            "right": right_node,
            "line": tok["line"]
        }, token_index
    
    return None, None


# <typecast_expr> ::= MAEK <expression> A <type> | MAEK <expression> <type>

def parse_typecast_expr(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "MAEK":
        return None, None
    line = tokens[token_index]["line"]
    token_index += 1

    expr_node, token_index = parse_required_expression(
        tokens, token_index, "expected expression after MAEK"
    )

    # optional, no return when not A
    if token_index < len(tokens) and tokens[token_index]["type"] == "A":
        token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "TYPE Literal":
        syntax_error(tokens, token_index, "expected target type in MAEK")

    target_type = tokens[token_index]["value"]
    return {
        "node_type":"TypecastExpr",
        "expr": expr_node,
        "target_type": target_type,
        "line": line
    },token_index + 1



# <typecast_stmt> ::= <variable> IS NOW A <type>

def parse_typecast_stmt(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None, None
    var_name = tokens[token_index]["value"]
    line = tokens[token_index]["line"]
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IS NOW A":
        return None, None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "TYPE Literal":
        syntax_error(tokens, token_index, "expected target type after IS NOW A")

    target_type = tokens[token_index]["value"]

    return {
        "node_type":"TypecastStmt",
        "name": var_name,
        "target_type": target_type,
        "line":line
    }, token_index + 1

# <assignment_stmt> ::= <variable> R <literal> | <variable> R <variable> | <variable> R <expression>
def parse_assignment_stmt(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None, None
    
    var_name = tokens[token_index]["value"]
    line = tokens[token_index]["line"]
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "R":
        return None, None
    token_index += 1

    expr_node, token_index = parse_required_expression(
        tokens, token_index, "expected expression after R"
    )

    return {
        "node_type":"AssignmentStmt",
        "name": var_name,
        "expr": expr_node,
        "line": line
    }, token_index


# <if_then_stmt> ::= <expression> <linebreak> O RLY? <linebreak> <if_clause> <else_clause> OIC

def parse_if_then_stmt(tokens, token_index, condition_expr=None):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        syntax_error(tokens, token_index, "expected a line break before O RLY?")

    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "O RLY?":
        return None, None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        syntax_error(tokens, token_index, "expected a line break after O RLY?")

    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # YA RLY should come first
    if token_index >= len(tokens) or tokens[token_index]["type"] != "YA RLY":
        syntax_error(tokens, token_index, "expected YA RLY after O RLY?")
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        syntax_error(tokens, token_index, "expected a line break after YA RLY")

    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # parse YA RLY body until MEBBE, NO WAI, or OIC
    then_body, token_index = parse_statement_list(
        tokens,
        token_index,
        stop_tokens={"MEBBE", "NO WAI", "OIC"}
    )

    if then_body is None:
        return None, None

    # stores all MEBBE conditions and their bodies
    mebbe_clauses = []

    while token_index < len(tokens) and tokens[token_index]["type"] == "MEBBE":
        token_index += 1

        # MEBBE should be followed by an expression
        mebbe_condition, token_index = parse_required_expression(
            tokens, token_index, "expected condition expression after MEBBE"
        )

        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            syntax_error(tokens, token_index, "expected a line break after MEBBE condition")

        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1

        # parse this MEBBE body until the next clause or OIC
        mebbe_body, token_index = parse_statement_list(
            tokens,
            token_index,
            stop_tokens={"MEBBE", "NO WAI", "OIC"}
        )

        if mebbe_body is None:
            return None, None

        mebbe_clauses.append({
            "condition": mebbe_condition,
            "body": mebbe_body
        })

    # NO WAI is optional
    else_body = []

    if token_index < len(tokens) and tokens[token_index]["type"] == "NO WAI":
        token_index += 1

        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            syntax_error(tokens, token_index, "expected a line break after NO WAI")

        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1

        else_body, token_index = parse_statement_list(
            tokens,
            token_index,
            stop_tokens={"OIC"}
        )

        if else_body is None:
            return None, None

    if token_index >= len(tokens) or tokens[token_index]["type"] != "OIC":
        syntax_error(tokens, token_index, "expected OIC to close O RLY?")

    return {
        "node_type": "IfStmt",
        "condition": condition_expr,
        "then_body": then_body,
        "mebbe_clauses": mebbe_clauses,
        "else_body": else_body
    }, token_index + 1



# switch case
# <switch_case_stmt> ::= WTF? <linebreak> <case_list> <default_case> OIC


def parse_switch_case_stmt(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "WTF?":
        return None, None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        syntax_error(tokens, token_index, "expected a line break after WTF?")
    
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # <case_list> / <case_stmt>
    # <case_stmt> ::= OMG <literal> <lineberak> <statement_list>
    cases = []
    while token_index < len(tokens) and tokens[token_index]["type"] == "OMG":
        token_index += 1 
        
        # Must be followed by a literal
        case_lit, new_index = parse_literal(tokens, token_index)
        if case_lit is None:
            syntax_error(tokens, token_index, "expected literal after OMG")
        token_index = new_index

        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            syntax_error(tokens, token_index, "expected a line break after OMG literal")
        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1

        # Parse case body until next OMG, OMGWTF, or OIC
        case_body, token_index = parse_statement_list(tokens, token_index, stop_tokens={"OMG", "OMGWTF", "OIC"})
        if case_body is None:
            return None, None

        cases.append({"literal": case_lit, "body": case_body})

    if not cases:
        syntax_error(tokens, token_index, "expected at least one OMG case after WTF?")

    # <default_case> ::= OMGWTF <linebreak> <statement_list>
    default_body = []
    if token_index < len(tokens) and tokens[token_index]["type"] == "OMGWTF":
        token_index += 1
        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            syntax_error(tokens, token_index, "expected a line break after OMGWTF")
        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1
        
        default_body, token_index = parse_statement_list(tokens, token_index, stop_tokens={"OIC"})
        if token_index is None:
            return None, None

    if token_index >= len(tokens) or tokens[token_index]["type"] != "OIC":
        syntax_error(tokens, token_index, "expected OIC to close WTF?")

    return {
        "node_type": "SwitchStmt",
        "cases": cases,
        "default_body":default_body
    },token_index + 1


# loop stmt
# <loop_stmt> ::= IM IN YR <label> <operation> YR <variable> <loop_condition> <linebreak> <statement_list> IM OUTTA YR <label>

def parse_loop_stmt(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IM IN YR":
        return None, None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        syntax_error(tokens, token_index, "expected loop label after IM IN YR")

    start_label = tokens[token_index]["value"]
    token_index += 1

    #<operation>
    if token_index >= len(tokens) or tokens[token_index]["type"] not in ("UPPIN", "NERFIN"):
        syntax_error(tokens, token_index, "expected UPPIN or NERFIN after loop label")
    op = tokens[token_index]["type"]
    token_index += 1


    # YR
    if token_index >= len(tokens) or tokens[token_index]["type"] != "YR":
        syntax_error(tokens, token_index, "expected YR after loop operation")
    token_index += 1

    # variable
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        syntax_error(tokens, token_index, "expected loop variable after YR")
    var_name = tokens[token_index]["value"]
    token_index += 1

    # <loop_cond>
    cond_type = None
    cond_expr = None
    if token_index < len(tokens) and tokens[token_index]["type"] in ("TIL", "WILE"):
        cond_type = tokens[token_index]["type"]
        token_index += 1
        cond_expr, token_index = parse_required_expression(
            tokens, token_index, f"expected condition expression after {cond_type}"
        )

    #<linebreak>
    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        syntax_error(tokens, token_index, "expected a line break after loop header")
    
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    #<statement_list>
    body, token_index = parse_statement_list(tokens, token_index, stop_tokens={"IM OUTTA YR"})
    if body is None:
        return None, None


    if token_index >= len(tokens) or tokens[token_index]["type"] != "IM OUTTA YR":
        syntax_error(tokens, token_index, "expected IM OUTTA YR to close the loop")
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        syntax_error(tokens, token_index, "expected loop label after IM OUTTA YR")
    
    end_label = tokens[token_index]["value"]
    if start_label != end_label:            # start label and end label must match
        syntax_error(tokens, token_index, f"expected closing loop label '{start_label}', found '{end_label}'")

    return {
        "node_type":"LoopStmt",
        "label": start_label,
        "op": op,
        "variable": var_name,
        "cond_type": cond_type,
        "cond_expr": cond_expr,
        "body": body
    },token_index + 1





# function def
#<function_def> ::= HOW IZ I <function_name> <parameter_list> <linebreak> <statement_list> IF U SAY SO

def parse_function_def(tokens, token_index):
    # <function_def> 
    if token_index >= len(tokens) or tokens[token_index]["type"] != "HOW IZ I":
        return None, None
    token_index += 1

    # <function_name>
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        syntax_error(tokens, token_index, "expected function name after HOW IZ I")
    func_name = tokens[token_index]["value"]
    token_index += 1

    # <parameter_list>
    params, token_index = parse_parameter_list(tokens, token_index)

    # <linebreak>
    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        syntax_error(tokens, token_index, "expected a line break after function header")
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # Parse function body until "IF U SAY SO"
    body, token_index = parse_statement_list(tokens, token_index, stop_tokens={"IF U SAY SO"})
    if body is None:
        return None, None

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IF U SAY SO":
        syntax_error(tokens, token_index, "expected IF U SAY SO to close the function")

    return {
        "node_type":"FunctionDef",
        "name": func_name,
        "params": params,
        "body": body
    },token_index + 1




# func call
# <function_call> ::= I IZ <function_name> <argument_list> MKAY

def parse_function_call(tokens, token_index):
    # <function_call> 
    if token_index >= len(tokens) or tokens[token_index]["type"] != "I IZ":
        return None, None
    line = tokens[token_index]["line"]
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        syntax_error(tokens, token_index, "expected function name after I IZ")
    func_name = tokens[token_index]["value"]
    token_index += 1

    args, token_index = parse_argument_list(tokens, token_index)

    if token_index >= len(tokens) or tokens[token_index]["type"] != "MKAY":
        syntax_error(tokens, token_index, "expected MKAY to close the function call")

    return {
        "node_type": "FunctionCall",
        "name": func_name,
        "args": args,
        "line": line
    },token_index + 1


# return
#<return_stmt> ::= FOUND YR <expression> | GTFO
def parse_return_stmt(tokens, token_index):
    if token_index >= len(tokens):
        return None, None

    t_type = tokens[token_index]["type"]
    line = tokens[token_index]["line"]
    # either FOUND YR
    if t_type == "FOUND YR":
        token_index += 1
        expr_node, token_index = parse_required_expression(
            tokens, token_index, "expected expression after FOUND YR"
        )
        return {
            "node_type":"ReturnStmt",
            "op": "FOUND YR",
            "expr": expr_node,
            "line": line
        }, token_index

    # or GTFO
    elif t_type == "GTFO":
        return {
            "node_type":"ReturnStmt",
            "op":"GTFO",
            "expr": None,
            "line":line
        },token_index + 1

    return None, None



# parameter list 
# <parameter_list> ::= YR <variable> <additional_params>
# <additional_params> ::= AN YR <variable> <additional_params>
def parse_parameter_list(tokens, token_index):
    params = []
    if token_index >= len(tokens) or tokens[token_index]["type"] != "YR":
        return params, token_index  
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        syntax_error(tokens, token_index, "expected parameter name after YR")
    params.append(tokens[token_index]["value"])
    token_index += 1

    # <additional_params> 
    while (token_index + 1 < len(tokens)
            and tokens[token_index]["type"] == "AN"
            and tokens[token_index + 1]["type"] == "YR"):
        token_index += 2  # Consume "AN" and "YR"

        if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
            syntax_error(tokens, token_index, "expected parameter name after AN YR")
        params.append(tokens[token_index]["value"])
        token_index += 1

    if token_index < len(tokens):
        if tokens[token_index]["type"] == "YR":
            syntax_error(tokens, token_index, "expected AN before the next parameter")
        if tokens[token_index]["type"] == "AN":
            syntax_error(tokens, token_index + 1, "expected YR after AN before the next parameter")

    return params, token_index

# argument list
# <argument_list> ::= YR <expression> <additional_args> 
# <additional_args> ::= AN YR <expression> <additional_args> 

def parse_argument_list(tokens, token_index):
    # <argument_list>
    args = []
    if token_index >= len(tokens) or tokens[token_index]["type"] != "YR":
        return args, token_index  
    token_index += 1

    # expression
    first_arg, token_index = parse_required_expression(
        tokens, token_index, "expected argument expression after YR"
    )
    args.append(first_arg)

    # <additional_args>
    while (token_index + 1 < len(tokens) 
           and tokens[token_index]["type"] == "AN"
           and tokens[token_index + 1]["type"] == "YR"):
        token_index += 2  # Consume "AN" and "YR"

        next_arg, token_index = parse_required_expression(
            tokens, token_index, "expected argument expression after AN YR"
        )
        args.append(next_arg)

    if token_index < len(tokens):
        if tokens[token_index]["type"] == "YR":
            syntax_error(tokens, token_index, "expected AN before the next argument")
        if tokens[token_index]["type"] == "AN":
            syntax_error(tokens, token_index + 1, "expected YR after AN before the next argument")

    return args, token_index