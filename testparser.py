from interpreter import tokenize  
from parser import parse    

def run_test(code_snippet, test_name="Test"):
    print(f"--- Running: {test_name} ---")
    
    # 1. Tokenize the code snippet
    tokens = tokenize(code_snippet)
    print("Tokens generated:")
    for t in tokens:
        print(f"  {t}")
        
    # 2. Run the parser
    result = parse(tokens)
    
    # 3. Check results
    # If your parse() returns True/False or final index:
    if result is True or (isinstance(result, int) and result >= len(tokens)):
        print(f" RESULT: SUCCESS (Syntactically Valid!)\n")
    else:
        print(f" RESULT: FAILED (Syntax Error at index {result})\n")

# --- Example Test Cases ---
test_code_1 = """
HAI
WAZZUP
  I HAS A i ITZ 0
BUHBYE
IM IN YR my_loop UPPIN YR i TIL BOTH SAEM i AN 3
  VISIBLE i
IM OUTTA YR my_loop
KTHXBYE
"""

run_test(test_code_1, "Basic Declaration and Print")