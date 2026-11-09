from lexer import tokenize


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

    # Skip any leading newlines before HAI 
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    if token_index >= len(tokens):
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

    token_index = parse_statement_list(tokens, token_index, stop_tokens={"KTHXBYE"})
    if token_index is None:
        return False
    
    # reached the end without finding KTHXBYE
    if token_index >= len(tokens):
        return False

    if tokens[token_index]["type"] != "KTHXBYE":
        return token_index

    token_index += 1

    # skips possible newlines after KTHXBYE
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    
    # valid only if there are no other tokens after KTHXBYE
    if token_index == len(tokens):
        return True
    
    return token_index



#-------- 
# <print> ::= VISIBLE <output_list>
# <output_list> ::= <expression> + <output_list> | <expression>
def parse_print(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "VISIBLE":
        return None
    token_index += 1

    token_index = parse_expression(tokens, token_index)
    if token_index is None:
        return None

    while token_index < len(tokens) and tokens[token_index]["type"] == "PLUS":
        token_index += 1  

        token_index = parse_expression(tokens, token_index)
        if token_index is None:
            return None

    return token_index


# <input_stmt> ::= GIMMEH <variable>
def parse_input_stmt(tokens, token_index):

    if token_index >= len(tokens) or tokens[token_index]["type"] != "GIMMEH":
        return None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None
    token_index += 1

    return token_index


# <statement_list> ::= <statement> <linebreak> <statement_list> | e
def parse_statement_list(tokens, token_index, stop_tokens):     # stop tokens = closing keyword (KTHNXBYE, OIC, etc.)
    while token_index < len(tokens):
        if tokens[token_index]["type"] in stop_tokens:
            return token_index

        token_index = parse_statement(tokens, token_index)
        if token_index is None:
            return None

        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            return None
        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1

    return token_index


# <statement> ::= <print> | <assignment_stmt> | <if_then_stmt> | <switch_case_stmt> | <loop_stmt> | <function_call> | <return_stmt>


def parse_statement(tokens, token_index):
    if token_index >= len(tokens):
        return None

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
        expr_index = parse_expression(tokens, token_index)
        if expr_index is None:
            return None
        
        lookahead = expr_index
        while lookahead < len(tokens) and tokens[lookahead]["type"] == "NEWLINE":
            lookahead += 1

        if lookahead < len(tokens) and tokens[expr_index]["type"] == "O RLY?":
            return parse_if_then_stmt(tokens, expr_index)
            
        return expr_index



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


#<comparison_expr> ::= BOTH SAEM <expression> AN <expression> | DIFFRINT <expression> AN <expression>
def parse_comparison_expr(tokens, token_index):
    if token_index >= len(tokens):
        return None
    
    t_type = tokens[token_index]["type"]
    if t_type in ("BOTH SAEM", "DIFFRINT"):
        token_index += 1
        token_index = parse_expression(tokens, token_index)
        if token_index is None or token_index >= len(tokens) or tokens[token_index]["type"] != "AN":
            return None
        token_index += 1
        return parse_expression(tokens, token_index)

    return None


# <typecast_expr> ::= MAEK <expression> A <type> | MAEK <expression> <type>

def parse_typecast_expr(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "MAEK":
        return None
    token_index += 1

    token_index = parse_expression(tokens, token_index)
    if token_index is None:
        return None

    # optional, no return when not A
    if token_index < len(tokens) and tokens[token_index]["type"] == "A":
        token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "TYPE Literal":
        return None

    return token_index + 1



# <typecast_stmt> ::= <variable> IS NOW A <type>

def parse_typecast_stmt(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IS NOW A":
        return None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "TYPE Literal":
        return None

    return token_index + 1

# <assignment_stmt> ::= <variable> R <literal> | <variable> R <variable> | <variable> R <expression>
def parse_assignment_stmt(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "R":
        return None
    token_index += 1

    return parse_expression(tokens, token_index)


# <if_then_stmt> ::= <expression> <linebreak> O RLY? <linebreak> <if_clause> <else_clause> OIC

def parse_if_then_stmt(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        return None
    
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "O RLY?":
        return None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        return None
    
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # <if_clause> ::= YA RLY <linebreak> <statement_list>
    if token_index >= len(tokens) or tokens[token_index]["type"] != "YA RLY":
        return None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        return None
    
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    token_index = parse_statement_list(tokens, token_index, stop_tokens={"NO WAI", "OIC"})
    if token_index is None:
        return None
    
    # else clause
    if token_index < len(tokens) and tokens[token_index]["type"] == "NO WAI":
        token_index += 1
        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            return None
        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1
        
        token_index = parse_statement_list(tokens, token_index, stop_tokens={"OIC"})
        if token_index is None:
            return None

    if token_index >= len(tokens) or tokens[token_index]["type"] != "OIC":
        return None

    return token_index + 1



# switch case
# <switch_case_stmt> ::= WTF? <linebreak> <case_list> <default_case> OIC


def parse_switch_case_stmt(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "WTF?":
        return None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        return None
    
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # <case_list> / <case_stmt>
    # <case_stmt> ::= OMG <literal> <lineberak> <statement_list>
    has_case = False
    while token_index < len(tokens) and tokens[token_index]["type"] == "OMG":
        has_case = True
        token_index += 1 
        
        # Must be followed by a literal
        literal_types = ["NUMBR Literal", "NUMBAR Literal", "YARN Literal", "TROOF Literal"]
        if token_index >= len(tokens) or tokens[token_index]["type"] not in literal_types:
            return None
        token_index += 1

        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            return None
        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1

        # Parse case body until next OMG, OMGWTF, or OIC
        token_index = parse_statement_list(tokens, token_index, stop_tokens={"OMG", "OMGWTF", "OIC"})
        if token_index is None:
            return None

    if not has_case:
        return None

    # <default_case> ::= OMGWTF <linebreak> <statement_list>
    if token_index < len(tokens) and tokens[token_index]["type"] == "OMGWTF":
        token_index += 1
        if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
            return None
        while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
            token_index += 1
        
        token_index = parse_statement_list(tokens, token_index, stop_tokens={"OIC"})
        if token_index is None:
            return None

    if token_index >= len(tokens) or tokens[token_index]["type"] != "OIC":
        return None

    return token_index + 1


# loop stmt
# <loop_stmt> ::= IM IN YR <label> <operation> YR <variable> <loop_condition> <linebreak> <statement_list> IM OUTTA YR <label>

def parse_loop_stmt(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IM IN YR":
        return None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None

    start_label = tokens[token_index]["value"]
    token_index += 1

    #<operation>
    if token_index >= len(tokens) or tokens[token_index]["type"] not in ("UPPIN", "NERFIN"):
        return None
    token_index += 1


    # YR
    if token_index >= len(tokens) or tokens[token_index]["type"] != "YR":
        return None
    token_index += 1

    # variable
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None
    token_index += 1

    # <loop_cond>
    if token_index < len(tokens) and tokens[token_index]["type"] in ("TIL", "WILE"):
        token_index += 1
        token_index = parse_expression(tokens, token_index)
        if token_index is None:
            return None

    #<linebreak>
    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        return None
    
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    #<statement_list>
    token_index = parse_statement_list(tokens, token_index, stop_tokens={"IM OUTTA YR"})
    if token_index is None:
        return None


    if token_index >= len(tokens) or tokens[token_index]["type"] != "IM OUTTA YR":
        return None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None
    
    end_label = tokens[token_index]["value"]
    if start_label != end_label:            # start label and end label must match
        return None

    return token_index + 1





# function def
#<function_def> ::= HOW IZ I <function_name> <parameter_list> <linebreak> <statement_list> IF U SAY SO

def parse_function_def(tokens, token_index):
    # <function_def> 
    if token_index >= len(tokens) or tokens[token_index]["type"] != "HOW IZ I":
        return None
    token_index += 1

    # <function_name>
    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None
    token_index += 1

    # <parameter_list>
    token_index = parse_parameter_list(tokens, token_index)
    if token_index is None:
        return None

    # <linebreak>
    if token_index >= len(tokens) or tokens[token_index]["type"] != "NEWLINE":
        return None
    while token_index < len(tokens) and tokens[token_index]["type"] == "NEWLINE":
        token_index += 1

    # Parse function body until "IF U SAY SO"
    token_index = parse_statement_list(tokens, token_index, stop_tokens={"IF U SAY SO"})
    if token_index is None:
        return None

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IF U SAY SO":
        return None

    return token_index + 1




# func call
# <function_call> ::= I IZ <function_name> <argument_list> MKAY

def parse_function_call(tokens, token_index):
    # <function_call> 
    if token_index >= len(tokens) or tokens[token_index]["type"] != "I IZ":
        return None
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None
    token_index += 1

    token_index = parse_argument_list(tokens, token_index)
    if token_index is None:
        return None

    if token_index >= len(tokens) or tokens[token_index]["type"] != "MKAY":
        return None

    return token_index + 1


# return
#<return_stmt> ::= FOUND YR <expression> | GTFO
def parse_return_stmt(tokens, token_index):
    if token_index >= len(tokens):
        return None

    t_type = tokens[token_index]["type"]

    # either FOUND YR
    if t_type == "FOUND YR":
        token_index += 1
        return parse_expression(tokens, token_index)

    # or GTFO
    elif t_type == "GTFO":
        return token_index + 1

    return None



# parameter list 
# <parameter_list> ::= YR <variable> <additional_params>
# <additional_params> ::= AN YR <variable> <additional_params>
def parse_parameter_list(tokens, token_index):
    if token_index >= len(tokens) or tokens[token_index]["type"] != "YR":
        return token_index  
    token_index += 1

    if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
        return None
    token_index += 1

    # <additional_params> 
    while token_index < len(tokens) and tokens[token_index]["type"] == "AN YR":
        token_index += 1  # Consume "AN YR"

        if token_index >= len(tokens) or tokens[token_index]["type"] != "IDENTIFIER":
            return None
        token_index += 1

    return token_index

# argument list
# <argument_list> ::= YR <expression> <additional_args> 
# <additional_args> ::= AN YR <expression> <additional_args> 

def parse_argument_list(tokens, token_index):
    # <argument_list>
    if token_index >= len(tokens) or tokens[token_index]["type"] != "YR":
        return token_index  
    token_index += 1

    # expression
    token_index = parse_expression(tokens, token_index)
    if token_index is None:
        return None

    # <additional_args>
    while token_index < len(tokens) and tokens[token_index]["type"] == "AN YR":
        token_index += 1  # Consume "AN YR"

        token_index = parse_expression(tokens, token_index)
        if token_index is None:
            return None

    return token_index