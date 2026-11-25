# ------------- helper func -----------------------------#
def semantic_error(message, line=None):
    if line is not None:
        raise RuntimeError(f"Semantic error at line {line}: {message}") # end the program after raise
    raise RuntimeError(f"Semantic Error: {message}")

# ======================= SEMANTICS CONT. ======================= # 

def to_troof(val_obj):
    val_type = val_obj["type"]
    value = val_obj["value"]

    # NOOB is always treated as false
    if val_type == "NOOB":
        return {"type": "TROOF", "value": "FAIL"}

    # zero values are false, non-zero values are true
    if val_type in ("NUMBR", "NUMBAR"):
        if value == 0:
            return {"type": "TROOF", "value": "FAIL"}
        return {"type": "TROOF", "value": "WIN"}

    # empty string is false, non-empty string is true
    if val_type == "YARN":
        if value == "":
            return {"type": "TROOF", "value": "FAIL"}
        return {"type": "TROOF", "value": "WIN"}

    # already a TROOF, so just return it as is
    if val_type == "TROOF":
        return val_obj


def cast_value(val_obj, target_type, line=None):
    val_type = val_obj["type"]
    value = val_obj["value"]

    if val_type == target_type:
        return val_obj

    # casts any value to TROOF
    if target_type == "TROOF":
        return to_troof(val_obj)

    # casts to NUMBR
    if target_type == "NUMBR":

        # NOOB becomes 0
        if val_type == "NOOB":
            return {"type": "NUMBR", "value": 0}

        # WIN becomes 1 and FAIL becomes 0
        if val_type == "TROOF":
            if value == "WIN":
                return {"type": "NUMBR", "value": 1}
            return {"type": "NUMBR", "value": 0}

        # removes the decimal portion
        if val_type == "NUMBAR":
            return {"type": "NUMBR", "value": int(value)}

        # converts a numeric YARN to NUMBR
        if val_type == "YARN":
            try:
                return {"type": "NUMBR", "value": int(float(value))}
            except ValueError:
                semantic_error(f"Cannot cast '{value}' to NUMBR", line)

        # casts to NUMBAR
    
    if target_type == "NUMBAR":

        # NOOB becomes 0.0
        if val_type == "NOOB":
            return {"type": "NUMBAR", "value": 0.0}

        # WIN becomes 1.0 and FAIL becomes 0.0
        if val_type == "TROOF":
            if value == "WIN":
                return {"type": "NUMBAR", "value": 1.0}
            return {"type": "NUMBAR", "value": 0.0}

        # NUMBR becomes a floating point value
        if val_type == "NUMBR":
            return {"type": "NUMBAR", "value": float(value)}

        # converts a numeric YARN to NUMBAR
        if val_type == "YARN":
            try:
                return {"type": "NUMBAR", "value": float(value)}
            except ValueError:
                semantic_error(f"Cannot cast '{value}' to NUMBAR", line)
    
        # casts to YARN
    
    if target_type == "YARN":

        # NOOB becomes an empty string
        if val_type == "NOOB":
            return {"type": "YARN", "value": ""}

        # TROOF keeps WIN or FAIL as text
        if val_type == "TROOF":
            return {"type": "YARN", "value": value}

        # NUMBR becomes its string form
        if val_type == "NUMBR":
            return {"type": "YARN", "value": str(value)}

        # NUMBAR becomes a string truncated to two decimal places (spec: typecasting table)
        # cuts the text instead of int(value * 100), which turned 0.29 into 0.28 because of float error
        # + 0.0 keeps tiny negatives like -0.001 from printing as -0.0
        if val_type == "NUMBAR":
            text = f"{value:.10f}"
            cut = text[:text.index(".") + 3]
            return {"type": "YARN", "value": str(float(cut) + 0.0)}
    
    # catches any unsupported typecasting
    semantic_error(
        f"Cannot cast {val_type} to {target_type}",
        line
    )
    
    
def to_number(val_obj, line=None):
    val_type = val_obj["type"]
    value = val_obj["value"]

    # already a numeric value
    if val_type in ("NUMBR", "NUMBAR"):
        return val_obj

    # WIN becomes 1 and FAIL becomes 0
    if val_type == "TROOF":
        if value == "WIN":
            return {"type": "NUMBR", "value": 1}
        return {"type": "NUMBR", "value": 0}

    # tries to convert a numeric YARN
    if val_type == "YARN":
        text = value

        # removes the leading negative sign before checking the digits
        check_text = text[1:] if text.startswith("-") else text

        # valid numeric strings can only contain digits and at most one decimal point
        if (
            check_text == ""
            or check_text.count(".") > 1
            or not check_text.replace(".", "").isdigit()
        ):
            semantic_error(f"Cannot use '{value}' as a number", line)

        # decimal YARN becomes NUMBAR
        if "." in check_text:
            return {"type": "NUMBAR", "value": float(value)}

        # whole number YARN becomes NUMBR
        return {"type": "NUMBR", "value": int(value)}

    # NOOB and other unsupported values cannot be used in arithmetic
    semantic_error(f"Cannot use {val_type} as a number", line)
    
# ======================= SEMANTICS CONT. ======================= # 

#   Reads from AST made from parser.py
def evaluate_expr(expr_node, symbol_table):
    node_type = expr_node["node_type"]

    # if it is a Literal, return its type and its value
    if node_type == "Literal":
        return {
            "type": expr_node["data_type"],
            "value": expr_node["value"]
        }

    # variable
    elif node_type == "Variable":
        var_name = expr_node["name"]
        line = expr_node.get("line")

        if var_name not in symbol_table:
            semantic_error(f"Undeclared variable '{var_name}'", line)

        target = symbol_table[var_name]
        return {
            "type": target["type"],
            "value": target["value"]
        }

    # binary operation / 2 operands
    elif node_type == "BinaryOp":
        op = expr_node["op"]
        line = expr_node.get("line")

        # evaluate the left and right node
        left = evaluate_expr(expr_node["left"], symbol_table)
        right = evaluate_expr(expr_node["right"], symbol_table)

        # check if binaryop is an arithmetic evalutation
        if op in ("SUM OF", "DIFF OF", "PRODUKT OF", "QUOSHUNT OF", "MOD OF", "BIGGR OF", "SMALLR OF"):
            
            # converts both operands to numeric values first
            left_num = to_number(left, line)
            right_num = to_number(right, line)

            l_val = left_num["value"]
            r_val = right_num["value"]

            # if either operand is NUMBAR, the result is also NUMBAR
            if "NUMBAR" in (left_num["type"], right_num["type"]):
                result_type = "NUMBAR"
            else:
                result_type = "NUMBR"

            if op == "SUM OF":
                res = l_val + r_val

            elif op == "DIFF OF":
                res = l_val - r_val

            elif op == "PRODUKT OF":
                res = l_val * r_val

            elif op == "QUOSHUNT OF":
                if r_val == 0:
                    semantic_error("Division by zero", line)

                if result_type == "NUMBAR":
                    res = l_val / r_val
                else:
                    res = int(l_val // r_val)

            elif op == "MOD OF":
                if r_val == 0:
                    semantic_error("Modulo by zero", line)

                res = l_val % r_val

            elif op == "BIGGR OF":
                res = max(l_val, r_val)

            elif op == "SMALLR OF":
                res = min(l_val, r_val)

            return {"type": result_type, "value": float(res) if result_type == "NUMBAR" else int(res)}

        # checks if binaryop is a boolean operation
        if op in ("BOTH OF", "EITHER OF", "WON OF"):

            # converts both operands to TROOF first
            left_bool = to_troof(left)["value"] == "WIN"
            right_bool = to_troof(right)["value"] == "WIN"

            # AND
            if op == "BOTH OF":
                result = left_bool and right_bool

            # OR
            elif op == "EITHER OF":
                result = left_bool or right_bool

            # XOR
            else:
                result = left_bool != right_bool

            # boolean operations always return a TROOF
            if result:
                return {"type": "TROOF", "value": "WIN"}

        # checks if binaryop is a comparison operation
        if op in ("BOTH SAEM", "DIFFRINT"):
            
            # operands must have the same type since comparisons do not perform implicit typecasting
            if left["type"] != right["type"]:
                is_equal = False
            else:
                is_equal = left["value"] == right["value"]

            # BOTH SAEM checks if both values are equal
            if op == "BOTH SAEM":
                result = is_equal

            # DIFFRINT checks if both values are different
            else:
                result = not is_equal

            # comparison operations always return a TROOF
            if result:
                return {"type": "TROOF", "value": "WIN"}

            return {"type": "TROOF", "value": "FAIL"}

        return {"type": "TROOF", "value": "FAIL"}
        
    # NOT only has one operand
    elif node_type == "UnaryOp":
        operand = evaluate_expr(expr_node["operand"], symbol_table)

        # converts the operand to TROOF first
        operand_bool = to_troof(operand)["value"]

        # reverses the TROOF value
        if operand_bool == "WIN":
            return {"type": "TROOF", "value": "FAIL"}
        
        return {"type": "TROOF", "value": "WIN"}

    # ALL OF and ANY OF can have multiple operands
    elif node_type == "Any/AllOP":
        op = expr_node["op"]

        bool_values = []

        # evaluates every operand and converts it to TROOF
        for operand_node in expr_node["operands"]:
            operand = evaluate_expr(operand_node, symbol_table)
            operand_bool = to_troof(operand)["value"] == "WIN"
            bool_values.append(operand_bool)

        # ALL OF works like AND for all operands
        if op == "ALL OF":
            result = all(bool_values)

        # ANY OF works like OR for all operands
        else:
            result = any(bool_values)

        # converts the Python boolean back to LOLCODE TROOF
        if result:
            return {"type": "TROOF", "value": "WIN"}

        return {"type": "TROOF", "value": "FAIL"}
    
    # MAEK typecasting expression
    elif node_type == "TypecastExpr":

        # evaluates the expression first
        value = evaluate_expr(expr_node["expr"], symbol_table)

        # casts the evaluated value to the target type
        return cast_value(
            value,
            expr_node["target_type"],
            expr_node.get("line")
        )

    # joins multiple values into one YARN (SMOOSH)
    elif node_type == "SmooshOp":
        parts = []

        # evaluates every operand and converts it to YARN
        for operand_node in expr_node["operands"]:
            operand = evaluate_expr(operand_node, symbol_table)
            yarn_value = cast_value(
                operand,
                "YARN",
                expr_node.get("line")
            )

            parts.append(yarn_value["value"])

        # joins all converted values without spaces
        return {
            "type": "YARN",
            "value": "".join(parts)
        }
    
    # handles function calls using I IZ
    elif node_type == "FunctionCall":
        func_name = expr_node["name"]
        args = expr_node["args"]
        line = expr_node.get("line")

        # checks if the function exists
        if func_name not in symbol_table["functions"]:
            semantic_error(
                f"Undefined function '{func_name}'",
                line
            )

        func = symbol_table["functions"][func_name]
        params = func["params"]

        # number of arguments must match the number of parameters
        if len(args) != len(params):
            semantic_error(
                f"Function '{func_name}' expected {len(params)} arguments but got {len(args)}",
                line
            )

        # evaluates all arguments first
        arg_values = []

        for arg in args:
            arg_values.append(
                evaluate_expr(arg, symbol_table)
            )

        # creates a separate symbol table for the function
        local_table = {
            "IT": {"type": "NOOB", "value": None},
            "functions": symbol_table["functions"]
        }

        # parameters become local variables
        for i in range(len(params)):
            local_table[params[i]] = {
                "type": arg_values[i]["type"],
                "value": arg_values[i]["value"]
            }

        # executes the function body
        for func_stmt in func["body"]:
            result = execute_statement(
                func_stmt,
                local_table
            )

            # FOUND YR returns a value
            if result is not None and result.get("control") == "FOUND YR":
                return result["value"]

            # GTFO returns NOOB from a function
            if result is not None and result.get("control") == "GTFO":
                return {
                    "type": "NOOB",
                    "value": None
                }

        # reaching the end also returns NOOB
        return {
            "type": "NOOB",
            "value": None
        }

    semantic_error(f"Unsupported expression node '{node_type}'")
                   

def declare_var(symbol_table, name, val_obj, line=None):

    # it should only be declared once by the system (if tama pagkakaintindi ko)?
    if name == "IT":
        semantic_error("Cannot redeclare implicit variable 'IT'", line)
    if name in symbol_table:
        semantic_error(f"Variable '{name}' is already declared", line)

    symbol_table[name] = val_obj


def execute_statement(stmt, symbol_table):
    node_type = stmt["node_type"]
    line = stmt.get("line")

    # variable assignment: x R <expression>
    if node_type == "AssignmentStmt":
        var_name = stmt["name"]

        if var_name not in symbol_table:
            semantic_error(f"Undeclared variable '{var_name}'", line)

        value = evaluate_expr(stmt["expr"], symbol_table)
        symbol_table[var_name] = value
        symbol_table["IT"] = value
        return

    # standalone expression
    if node_type == "ExprStmt":
        value = evaluate_expr(stmt["expr"], symbol_table)
        symbol_table["IT"] = value
        return

    # VISIBLE
    if node_type == "PrintStmt":
        values = []
        last_value = None

        # evaluates every expression and converts it to YARN before printing
        for expr in stmt["expressions"]:
            value = evaluate_expr(expr, symbol_table)
            last_value = value

            yarn_value = cast_value(
                value,
                "YARN",
                line
            )

            values.append(yarn_value["value"])

        print("".join(values))

        # stores the already evaluated last expression in IT
        if last_value is not None:
            symbol_table["IT"] = last_value

        return

    # GIMMEH gets user input and stores it as a YARN
    if node_type == "InputStmt":
        var_name = stmt["name"]

        # variable must already exist
        if var_name not in symbol_table:
            semantic_error(
                f"Undeclared variable '{var_name}'",
                line
            )

        # input is always stored as a YARN
        user_input = input()

        value = {
            "type": "YARN",
            "value": user_input
        }

        symbol_table[var_name] = value
        symbol_table["IT"] = value
        return
    
    # handles O RLY? if-else statements
    if node_type == "IfStmt":

        # evaluates the expression before O RLY?
        condition = evaluate_expr(
            stmt["condition"],
            symbol_table
        )

        # the condition result is also stored in IT
        symbol_table["IT"] = condition

        # converts the condition to TROOF
        condition_bool = to_troof(condition)["value"] == "WIN"

        # YA RLY executes if the main condition is true
        if condition_bool:
            body = stmt["then_body"]

        else:
            body = None

            # checks each MEBBE condition in order
            for mebbe in stmt.get("mebbe_clauses", []):
                mebbe_condition = evaluate_expr(
                    mebbe["condition"],
                    symbol_table
                )

                # stores the result of the MEBBE condition in IT
                symbol_table["IT"] = mebbe_condition

                mebbe_bool = (
                    to_troof(mebbe_condition)["value"] == "WIN"
                )

                # executes the first MEBBE whose condition is true
                if mebbe_bool:
                    body = mebbe["body"]
                    break

            # if no MEBBE matched, use NO WAI
            if body is None:
                body = stmt["else_body"]

        # executes every statement inside the chosen body
        for body_stmt in body:
            result = execute_statement(
                body_stmt,
                symbol_table
            )

            # passes GTFO or FOUND YR back to the surrounding block
            if result is not None:
                return result

        return
    
    # handles permanent typecasting using IS NOW A
    if node_type == "TypecastStmt":
        var_name = stmt["name"]

        # variable must already exist before it can be typecast
        if var_name not in symbol_table:
            semantic_error(
                f"Undeclared variable '{var_name}'",
                line
            )

        # converts the current value then stores it back to the variable
        new_value = cast_value(
            symbol_table[var_name],
            stmt["target_type"],
            line
        )

        symbol_table[var_name] = new_value
        symbol_table["IT"] = new_value
        return
    
    # handles GTFO and FOUND YR
    if node_type == "ReturnStmt":

        # GTFO signals the current block to stop
        if stmt["op"] == "GTFO":
            return {
                "control": "GTFO"
            }

        # FOUND YR returns a value from a function
        if stmt["op"] == "FOUND YR":
            value = evaluate_expr(
                stmt["expr"],
                symbol_table
            )

            return {
                "control": "FOUND YR",
                "value": value
            }
    
    # handles WTF? switch-case statements
    if node_type == "SwitchStmt":
        it_value = symbol_table["IT"]
        matched = False

        # checks each OMG case
        for case in stmt["cases"]:
            case_value = evaluate_expr(
                case["literal"],
                symbol_table
            )

            # checks if IT and the case literal are equal
            if not matched:
                if (
                    it_value["type"] == case_value["type"]
                    and it_value["value"] == case_value["value"]
                ):
                    matched = True

            # once a case matches, succeeding cases also execute until GTFO
            if matched:
                for case_stmt in case["body"]:
                    result = execute_statement(
                        case_stmt,
                        symbol_table
                    )

                    if result is not None:
                        # GTFO only exits the switch
                        if result.get("control") == "GTFO":
                            return

                        # FOUND YR must continue outward to the function
                        if result.get("control") == "FOUND YR":
                            return result

        # executes the default case if no OMG case matched
        for default_stmt in stmt["default_body"]:
            result = execute_statement(
                default_stmt,
                symbol_table
            )

            if result is not None:
                # GTFO only exits the switch
                if result.get("control") == "GTFO":
                    return

                # FOUND YR must continue outward to the function
                if result.get("control") == "FOUND YR":
                    return result

        return

    # handles IM IN YR loops
    if node_type == "LoopStmt":
        var_name = stmt["variable"]

        # loop variable must already exist
        if var_name not in symbol_table:
            semantic_error(
                f"Undeclared variable '{var_name}'",
                line
            )

        while True:

            # checks the optional TIL or WILE condition
            if stmt["cond_type"] is not None:
                condition = evaluate_expr(
                    stmt["cond_expr"],
                    symbol_table
                )

                condition_bool = (
                    to_troof(condition)["value"] == "WIN"
                )

                # TIL stops when the condition becomes WIN
                if stmt["cond_type"] == "TIL" and condition_bool:
                    break

                # WILE stops when the condition becomes FAIL
                if stmt["cond_type"] == "WILE" and not condition_bool:
                    break

            # executes the loop body
            should_break = False

            for body_stmt in stmt["body"]:
                result = execute_statement(
                    body_stmt,
                    symbol_table
                )

                # GTFO exits the loop
                if result is not None and result.get("control") == "GTFO":
                    should_break = True
                    break

                # passes a function return outward
                if result is not None and result.get("control") == "FOUND YR":
                    return result

            if should_break:
                break

            # converts the loop variable to a numeric value
            numeric_value = to_number(
                symbol_table[var_name],
                line
            )

            # UPPIN adds 1 while NERFIN subtracts 1
            if stmt["op"] == "UPPIN":
                new_value = numeric_value["value"] + 1
            else:
                new_value = numeric_value["value"] - 1

            symbol_table[var_name] = {
                "type": numeric_value["type"],
                "value": new_value
            }

        return

    # handling function
    if node_type == "FunctionDef":
        symbol_table["functions"][stmt["name"]] = stmt
        return
    
    semantic_error(f"Unsupported statement node '{node_type}'", line)
    

def build_symbol_table(ast):
    symbol_table = {
        "IT": {"type": "NOOB", "value": None}
    }

    # stores all function definitions so function calls can find them later
    symbol_table["functions"] = {}

    for func in ast["functions"]:
        symbol_table["functions"][func["name"]] = func

    # check if a statement (inside hai and kthxbye) is declared as a function, if so, add it to functions in symbol table
    for stmt in ast["statements"]:
        if stmt["node_type"] == "FunctionDef":
            symbol_table["functions"][stmt["name"]] = stmt

    # check each declarations
    for decl in ast["declarations"]:
        var_name = decl["name"]
        value_node = decl["value"]
        line = decl["line"]

        if value_node is None:
            val_obj = {"type": "NOOB", "value": None}
        else:
            val_obj = evaluate_expr(value_node, symbol_table)

        declare_var(symbol_table, var_name, val_obj, line)

    # executes statements after declarations
    for stmt in ast["statements"]:
        execute_statement(stmt, symbol_table)

    # removes the internal function table before showing the final symbol table
    symbol_table.pop("functions")

    return symbol_table