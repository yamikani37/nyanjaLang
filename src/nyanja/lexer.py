"""Turns NyanjaLang source text into a list of tokens.

Each token remembers the line and column it came from, so errors can say
"Vuto pa mzere 3 · Error on line 3".
"""

import re
from typing import NamedTuple

from nyanja.errors import NyanjaError

# NyanjaLang keywords: Nyanja word -> token type.
KEYWORDS = {
    "nchito": "FUNCTION",
    "kalasi": "CLASS",
    "ngati": "IF",
    "zina": "ELSE",
    "pamene": "WHILE",
    "chita": "DO",
    "bwezera": "RETURN",
    "lembani": "PRINT",
    "choonadi": "TRUE",
    "boza": "FALSE",
    "pitirizani": "CONTINUE",
    "chokani": "BREAK",
    "kapena": "OR",
    "ndi": "AND",
    "ayi": "NOT",
    "mtundu": "TYPE",
    "konza": "MAKE",
    "tenga": "GET",
    "kuchokamu": "FROM",
}

# English meaning of each keyword. The IDE shows these in its sidebar.
# When you add a keyword above, add its gloss here too (a test checks this).
GLOSSES = {
    "nchito": "function",
    "kalasi": "class",
    "ngati": "if",
    "zina": "else",
    "pamene": "while",
    "chita": "do",
    "bwezera": "return",
    "lembani": "print",
    "choonadi": "true",
    "boza": "false",
    "pitirizani": "continue",
    "chokani": "break",
    "kapena": "or",
    "ndi": "and",
    "ayi": "not",
    "mtundu": "type",
    "konza": "make",
    "tenga": "import",
    "kuchokamu": "from",
}

# Keywords the interpreter understands today. The rest are reserved:
# they are open issues waiting for a contributor (see docs/ISSUES.md).
IMPLEMENTED = {
    "nchito", "ngati", "zina", "pamene", "bwezera", "lembani", "choonadi", "boza",
}


class Token(NamedTuple):
    type: str
    value: str
    line: int
    col: int


# Order matters: longer operators must come before their prefixes
# ("==" before "=", "+=" before "+").
TOKEN_SPEC = [
    ("COMMENT", r"//[^\n]*"),
    ("NUMBER", r"\d+(?:\.\d+)?"),
    ("STRING", r'"[^"\n]*"'),
    ("ID", r"[A-Za-z_]\w*"),
    ("PLUS_ASSIGN", r"\+="),
    ("MINUS_ASSIGN", r"-="),
    ("MULT_ASSIGN", r"\*="),
    ("DIV_ASSIGN", r"/="),
    ("OP", r"==|!=|<=|>=|[+\-*/%<>]"),
    ("ASSIGN", r"="),
    ("END", r";"),
    ("LPAREN", r"\("),
    ("RPAREN", r"\)"),
    ("LBRACE", r"\{"),
    ("RBRACE", r"\}"),
    ("COMMA", r","),
    ("NEWLINE", r"\n"),
    ("SKIP", r"[ \t\r]+"),
    ("UNTERMINATED", r'"[^"\n]*'),
    ("MISMATCH", r"."),
]

TOKEN_REGEX = re.compile("|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC))


def keyword_table():
    """Every keyword with its token type, English gloss and whether it works yet."""
    return [
        {"word": word, "type": kind, "en": GLOSSES[word], "ready": word in IMPLEMENTED}
        for word, kind in KEYWORDS.items()
    ]


def tokenize(code):
    tokens = []
    line = 1
    line_start = 0
    for match in TOKEN_REGEX.finditer(code):
        kind = match.lastgroup
        value = match.group()
        col = match.start() - line_start + 1

        if kind == "NEWLINE":
            line += 1
            line_start = match.end()
            continue
        if kind in ("SKIP", "COMMENT"):
            continue
        if kind == "UNTERMINATED":
            raise NyanjaError(
                "Mawu sanatsekedwe ndi \"",
                'String is missing its closing "',
                line,
            )
        if kind == "MISMATCH":
            raise NyanjaError(
                f"Chizindikiro '{value}' sichidziwika",
                f"Unknown character '{value}'",
                line,
            )
        if kind == "ID" and value in KEYWORDS:
            kind = KEYWORDS[value]

        tokens.append(Token(kind, value, line, col))
    return tokens
