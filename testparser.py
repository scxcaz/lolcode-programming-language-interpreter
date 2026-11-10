import pprint
from lexer import tokenize
from parser import parse  
from semantics import build_symbol_table

sample_code = """
HAI
WAZZUP
    I HAS A x ITZ 10
    I HAS A msg ITZ "Result: "
    I HAS A total ITZ SUM OF x AN 5
BUHBYE
VISIBLE total
KTHXBYE
"""

def run_test():
    print("--- 1. TOKENIZING ---")
    tokens = tokenize(sample_code)
    print(f"Total tokens generated: {len(tokens)}\n")
    
    print("Generated Tokens List:")
    pprint.pprint(tokens, sort_dicts=False, width=100)
    print("\n" + "="*40 + "\n")

    print("--- 2. PARSING & BUILDING AST ---")
    ast = parse(tokens)

    if ast is None:
        print("Syntax Error: Parser returned None.")
    else:
        print("Parse Successful! Generated AST:\n")
        pprint.pprint(ast, sort_dicts=False, indent=2, width=100)

    print("--- 3. SEMANTIC ANALYSIS & SYMBOL TABLE ---")
    try:
        symbol_table = build_symbol_table(ast)
        print("Successfully built Symbol Table:\n")
        pprint.pprint(symbol_table, sort_dicts=False)
    except Exception as e:
        print(f"Semantic Error: {e}")

if __name__ == "__main__":
    run_test()