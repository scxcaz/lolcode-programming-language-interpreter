# ------------- helper func -----------------------------#
def semantic_error(message, line=None):
    if line is not None:
        raise RuntimeError(f"Semantic error at line {line}: {message}") # end the program after raise
    raise RuntimeError(f"Semantic Error: {message}")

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
            l_val = left["value"]
            r_val = right["value"]

            if "NUMBAR" in (left["type"], right["type"]):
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

                # if numbar(float), normal division
                if result_type == "NUMBAR":
                    result = (l_val / r_val)

                # else, floor division
                else:
                    result = int(l_val // r_val)

            elif op == "MOD OF":
                if r_val == 0:
                    semantic_error("Modulo by zero", line)
                result = l_val % r_val

            elif op == "BIGGR OF":
                result = max(l_val, r_val)

            elif op == "SMALLR OF":
                result = min(l_val, r_val)

            return {"type": result_type, "value": float(res) if result_type == "NUMBAR" else int(res)}

    semantic_error(f"Unsupported expression node '{node_type}'")
                   

def declare_var(symbol_table, name, val_obj, line=None):

    # it should only be declared once by the system (if tama pagkakaintindi ko)?
    if name == "IT":
        semantic_error("Cannot redeclare implicit variable 'IT'", line)
    if name in symbol_table:
        semantic_error(f"Variable '{name}' is already declared", line)

    symbol_table[name] = val_obj

def build_symbol_table(ast):
    symbol_table = {
        "IT": {"type": "NOOB", "value":None}
    }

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

    return symbol_table