import pprint
from lexer import tokenize, LexError
from parser import parse  
from semantics import build_symbol_table
sample_code = """
HAI
  WAZZUP
    I HAS A choice ITZ 2
  BUHBYE

  BTW no GTFO anywhere, so execution falls through from the match onward
  choice
  WTF?
    OMG 1
      VISIBLE "one"
    OMG 2
      VISIBLE "two"
    OMG 3
      VISIBLE "three"
    OMGWTF
      VISIBLE "default"
  OIC
KTHXBYE



"""
# sample_code = """
# HAI

# BTW ==================== VARIABLES ====================

# WAZZUP
#     I HAS A num ITZ 10
#     I HAS A decimal ITZ 2.5
#     I HAS A text ITZ "5"
#     I HAS A truth ITZ WIN
#     I HAS A empty
#     I HAS A counter ITZ 1
# BUHBYE


# BTW ==================== ARITHMETIC ====================

# VISIBLE SUM OF num AN 5
# VISIBLE DIFF OF num AN 3
# VISIBLE PRODUKT OF num AN 2
# VISIBLE QUOSHUNT OF num AN 2
# VISIBLE MOD OF num AN 3
# VISIBLE BIGGR OF num AN 20
# VISIBLE SMALLR OF num AN 20

# BTW implicit numeric conversion
# VISIBLE SUM OF text AN 2
# VISIBLE SUM OF truth AN 4


# BTW ==================== BOOLEAN ====================

# VISIBLE BOTH OF WIN AN FAIL
# VISIBLE EITHER OF WIN AN FAIL
# VISIBLE WON OF WIN AN FAIL
# VISIBLE NOT WIN

# VISIBLE ALL OF WIN AN WIN AN FAIL MKAY
# VISIBLE ANY OF FAIL AN FAIL AN WIN MKAY


# BTW ==================== COMPARISON ====================

# VISIBLE BOTH SAEM 5 AN 5
# VISIBLE BOTH SAEM 5 AN 5.0
# VISIBLE DIFFRINT 5 AN 6


# BTW ==================== TYPECASTING ====================

# VISIBLE MAEK 12 A NUMBAR
# VISIBLE MAEK 3.14 A NUMBR
# VISIBLE MAEK "25" A NUMBR
# VISIBLE MAEK WIN A NUMBR

# num IS NOW A NUMBAR
# VISIBLE num


# BTW ==================== CONCATENATION ====================

# VISIBLE SMOOSH "num=" AN num AN ", decimal=" AN decimal
# VISIBLE SMOOSH "truth=" AN truth


# BTW ==================== ASSIGNMENT ====================

# num R 25
# VISIBLE num


# BTW ==================== IF-ELSE ====================

# BOTH SAEM num AN 25
# O RLY?
#     YA RLY
#         VISIBLE "num is 25"
#     NO WAI
#         VISIBLE "num is not 25"
# OIC


# BTW ==================== SWITCH ====================

# 2
# WTF?
#     OMG 1
#         VISIBLE "one"
#         GTFO
#     OMG 2
#         VISIBLE "two"
#         GTFO
#     OMG 3
#         VISIBLE "three"
#         GTFO
#     OMGWTF
#         VISIBLE "other"
# OIC


# BTW ==================== LOOPS ====================

# IM IN YR countup UPPIN YR counter TIL BOTH SAEM counter AN 4
#     VISIBLE counter
# IM OUTTA YR countup


# BTW ==================== FUNCTIONS ====================

# VISIBLE I IZ add YR 4 AN YR 6 MKAY
# VISIBLE I IZ choose YR 1 MKAY
# VISIBLE I IZ choose YR 2 MKAY

# BTW verifies pass-by-value
# VISIBLE num
# VISIBLE I IZ change YR num MKAY
# VISIBLE num

# BTW function with no returned value
# I IZ noReturn MKAY

# KTHXBYE


# BTW ==================== FUNCTION DEFINITIONS ====================

# HOW IZ I add YR x AN YR y
#     FOUND YR SUM OF x AN y
# IF U SAY SO


# HOW IZ I choose YR value
#     BOTH SAEM value AN 1
#     O RLY?
#         YA RLY
#             FOUND YR "first"
#         NO WAI
#             FOUND YR "other"
#     OIC
# IF U SAY SO


# HOW IZ I change YR value
#     value R 99
#     FOUND YR value
# IF U SAY SO


# HOW IZ I noReturn
#     VISIBLE "function finished without FOUND YR"
# IF U SAY SO

# """

def run_test():
    print("--- 1. TOKENIZING ---")
    try:
        tokens = tokenize(sample_code)
    except LexError as e:
        print(e)
        return
    
    print(f"Total tokens generated: {len(tokens)}\n")
    
    print("Generated Tokens List:")
    pprint.pprint(tokens, sort_dicts=False, width=100)
    print("\n" + "="*40 + "\n")

    print("--- 2. PARSING & BUILDING AST ---")
    # parses the tokens and catches specific syntax errors
    try:
        ast = parse(tokens)
    except SyntaxError as error:
        print(error)
        return

    # fallback for parser errors that do not have a specific message 
    if ast is None:
        print("Syntax error: the program does not follow LOLCODE syntax")
        return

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