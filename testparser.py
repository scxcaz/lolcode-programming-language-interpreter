from interpreter import tokenize  
from parser import parse    

def run_test(code_snippet, test_name="Test"):
    print(f"--- Running: {test_name} ---")
    
    
    tokens = tokenize(code_snippet)
    print("Tokens generated:")
    for t in tokens:
        print(f"  {t}")
        
    
    result = parse(tokens)
    
    
    if result is True or (isinstance(result, int) and result >= len(tokens)):
        print(f" RESULT: SUCCESS (Syntactically Valid!)\n")
    else:
        print(f" RESULT: FAILED (Syntax Error at index {result})\n")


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