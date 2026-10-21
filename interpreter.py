# -----------------------
#   CMSC 124 - Group 5 
# -----------------------
import re           # regex

TOKEN_SPECS = [                                     # note, i used \b since when testing in regex101.com, $ needs the last part to be the EOF, while \b is the end of a word (word boundary)  
    # literals

    ("YARN Literal",       r'^"[^"]*"'),                # anything inside double quotes (that is not a double quote)
    ("NUMBAR Literal",     r'^-?[0-9]+\.[0-9]+\b'),
    ("NUMBR Literal",      r'^-?[0-9]+\b'),
    ("TROOF Literal",      r'^(WIN|FAIL)\b'),
    ("TYPE Literal",       r'^(NOOB|NUMBR|NUMBAR|YARN|TROOF)\b'),

    ("HAI",                r'^HAI\b'),
    ("KTHXBYE",            r'^KTHXBYE\b'),
    ("WAZZUP",             r'^WAZZUP\b'),
    ("BUHBYE",             r'^BUHBYE\b'),
    ("BTW",                r'^BTW\b'),
    
    ("OBTW",               r'^OBTW\b'),
    ("TLDR",               r'^TLDR\b'),
    ("I HAS A",            r'^I HAS A\b'),
    ("ITZ",                r'^ITZ\b'),
    ("R",                  r'^R\b'),

    ("SUM OF",             r'^SUM OF\b'),
    ("DIFF OF",            r'^DIFF OF\b'),
    ("PRODUKT OF",         r'^PRODUKT OF\b'),
    ("QUOSHUNT OF",        r'^QUOSHUNT OF\b'),
    ("MOD OF",             r'^MOD OF\b'),
    
    ("BIGGR OF",           r'^BIGGR OF\b'),
    ("SMALLR OF",          r'^SMALLR OF\b'),
    ("BOTH OF",            r'^BOTH OF\b'),
    ("EITHER OF",          r'^EITHER OF\b'),
    ("WON OF",             r'^WON OF\b'),
    
    ("NOT",                r'^NOT\b'),
    ("ANY OF",             r'^ANY OF\b'),
    ("ALL OF",             r'^ALL OF\b'),
    ("BOTH SAEM",          r'^BOTH SAEM\b'),
    ("DIFFRINT",           r'^DIFFRINT\b'),
    
    ("SMOOSH",             r'^SMOOSH\b'),
    ("MAEK",               r'^MAEK\b'),
    ("A",                  r'^A\b'),
    ("IS NOW A",           r'^IS NOW A\b'),
    ("VISIBLE",            r'^VISIBLE\b'),
    
    ("GIMMEH",             r'^GIMMEH\b'),
    ("O RLY?",             r'^O RLY\?'),
    ("YA RLY",             r'^YA RLY\b'),
    ("MEBBE",              r'^MEBBE\b'),
    ("NO WAI",             r'^NO WAI\b'),
    
    ("OIC",                r'^OIC\b'),
    ("WTF?",               r'^WTF\?'),
    ("OMG",                r'^OMG\b'),
    ("OMGWTF",             r'^OMGWTF\b'),
    ("IM IN YR",           r'^IM IN YR\b'),
    
    ("UPPIN",              r'^UPPIN\b'),
    ("NERFIN",             r'^NERFIN\b'),
    ("YR",                 r'^YR\b'),
    ("TIL",                r'^TIL\b'),
    ("WILE",               r'^WILE\b'),
    
    ("IM OUTTA YR",        r'^IM OUTTA YR\b'),
    ("HOW IZ I",           r'^HOW IZ I\b'),
    ("IF U SAY SO",        r'^IF U SAY SO\b'),
    ("GTFO",               r'^GTFO\b'),
    ("FOUND YR",           r'^FOUND YR\b'),
    
    ("I IZ",               r'^I IZ\b'),
    ("MKAY",               r'^MKAY\b'),
    ("AN",                 r'^AN(?!\s+YR\b)\b'),
    ("AN YR",              r'^AN YR\b'),
    ("AN",                 r'^AN(?!\s+YR\b)\b'),
    ("AN YR",              r'^AN YR\b'),
]



# --- lexer starts here ----- (pakituloy nalang)
def tokenize(source_code):
    tokens = []                            # holds a dictionary per line has type (what identifier is this / comment), value (actual text), and line (line number)

    is_multiline = False
    line_num = 1
    
    lines = source_code.splitlines()        # split per line instead of per word

    for raw_line in lines:
        line = raw_line.strip()         # cleans by removing trailing and continuing lines
        if not line:                    # empty line
            line_num += 1
            continue

        has_code = False

        while len(line) > 0:             
            line = line.lstrip()
            if not line:
                break

            # ---- handles multiline ----- #
            if is_multiline:                    #tbd
                break


            # --- check for comments --- #
            if re.match(r'^OBTW\b', line):      # checks if this is a comment
                tokens.append({"type": "OBTW", "value": "OBTW", "line": line_num})
                line = line[4:].lstrip()
                continue

            if re.match(r'^BTW\b', line):
                tokens.append({"type": "BTW", "value": "BTW", "line": line_num})
                break

            # --- match standard tokens ----#
            matched = False

            for token_type, pattern in TOKEN_SPECS:         # uses the token specs (above), to check every pattern
                match = re.match(pattern, line)             # checks if the current pattern matches the start of line
                
                if match:
                    lexeme = match.group(0)                 # puts the matched text in lexeme
                    
                    # adds the matched token and its details to the list
                    tokens.append({"type": token_type,
                                  "value": lexeme,
                                  "line": line_num
                    })
                    
                    line = line[len(lexeme):]               # removes matched lexeme from the line
                    matched = True
                    break
            
            if not matched:
                print("Lexeme not recognized at line", line_num)
                break
                
        line_num += 1
    
    
    return tokens