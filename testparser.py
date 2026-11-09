import pprint
from lexer import tokenize
from parser import parse  

sample_code = """
HOW IZ I add_nums YR a AN YR b
    FOUND YR SUM OF a AN b
IF U SAY SO

HAI
WAZZUP
    I HAS A x ITZ 10
    I HAS A msg ITZ "Result: "
BUHBYE

BTW Call function with nested arithmetic expression
x R I IZ add_nums YR x AN YR PRODUKT OF 2 AN 3 MKAY
VISIBLE msg + x

BTW Conditional check
BOTH SAEM x AN 16
O RLY?
    YA RLY
        VISIBLE "Matched 16"
    NO WAI
        VISIBLE "Not 16"
OIC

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

if __name__ == "__main__":
    run_test()