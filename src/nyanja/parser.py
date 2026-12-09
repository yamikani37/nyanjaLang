"""Recursive-descent parser: tokens in, list of AST nodes out.

Grammar (lowest precedence first):

    program    := statement*
    statement  := assignment | print | return | function | if | while | expr ";"
    expression := comparison
    comparison := additive (("==" | "!=" | "<" | ">" | "<=" | ">=") additive)*
    additive   := term (("+" | "-") term)*
    term       := unary (("*" | "/" | "%") unary)*
    unary      := "-" unary | primary
    primary    := NUMBER | STRING | choonadi | boza | NAME | call | "(" expression ")"

Every node carries the line it started on, for error messages.
"""

from nyanja.errors import NyanjaError
from nyanja.lexer import KEYWORDS, IMPLEMENTED


class ASTNode:
    line = None

    def __repr__(self):
        fields = ", ".join(f"{k}={v!r}" for k, v in vars(self).items() if k != "line")
        return f"{type(self).__name__}({fields})"

    def _fields(self):
        return {k: v for k, v in vars(self).items() if k != "line"}

    def __eq__(self, other):
        # Line numbers are metadata: two nodes are equal if their content is.
        return type(self) is type(other) and self._fields() == other._fields()


def _node(cls):
    """Give a node class an __init__ that takes its fields plus line=."""
    fields = cls.__annotations__

    def __init__(self, *args, line=None):
        for name, value in zip(fields, args):
            setattr(self, name, value)
        self.line = line

    cls.__init__ = __init__
    return cls


@_node
class Number(ASTNode):
    value: object


@_node
class String(ASTNode):
    value: str


@_node
class Boolean(ASTNode):
    value: bool


@_node
class Variable(ASTNode):
    name: str


@_node
class UnaryOp(ASTNode):
    op: str
    operand: ASTNode


@_node
class BinaryOp(ASTNode):
    left: ASTNode
    op: str
    right: ASTNode


@_node
class Assignment(ASTNode):
    name: str
    value: ASTNode


@_node
class Print(ASTNode):
    expression: ASTNode


@_node
class Return(ASTNode):
    expression: ASTNode


@_node
class If(ASTNode):
    condition: ASTNode
    body: list
    else_body: object


@_node
class While(ASTNode):
    condition: ASTNode
    body: list


@_node
class Function(ASTNode):
    name: str
    params: list
    body: list


@_node
class Call(ASTNode):
    name: str
    args: list


# How to describe a token type a user forgot, in both languages.
EXPECTED = {
    "END": ("Mwaiwala `;` kumapeto", "Expected `;` at the end of the statement"),
    "RPAREN": ("Mwaiwala `)`", "Expected `)`"),
    "LPAREN": ("Mwaiwala `(`", "Expected `(`"),
    "LBRACE": ("Mwaiwala `{`", "Expected `{` to start the block"),
    "RBRACE": ("Mwaiwala `}`", "Expected `}` to close the block"),
    "ID": ("Pakufunika dzina", "Expected a name"),
}

COMPARISON = {"==", "!=", "<", ">", "<=", ">="}
ADDITIVE = {"+", "-"}
MULTIPLICATIVE = {"*", "/", "%"}
COMPOUND = {"PLUS_ASSIGN": "+", "MINUS_ASSIGN": "-", "MULT_ASSIGN": "*", "DIV_ASSIGN": "/"}
RESERVED_TYPES = {kind: word for word, kind in KEYWORDS.items() if word not in IMPLEMENTED}


def parse(tokens):
    i = 0

    def peek(offset=0):
        if i + offset < len(tokens):
            return tokens[i + offset]
        return None

    def peek_type(offset=0):
        tok = peek(offset)
        return tok.type if tok else None

    def last_line():
        if i > 0:
            return tokens[i - 1].line
        return tokens[0].line if tokens else 1

    def advance():
        nonlocal i
        tok = tokens[i]
        i += 1
        return tok

    def expect(kind):
        tok = peek()
        if tok is not None and tok.type == kind:
            return advance()
        ny, en = EXPECTED.get(kind, (f"Pakufunika {kind}", f"Expected {kind}"))
        if tok is not None:
            en += f", but found `{tok.value}`"
        # A missing ";" or ")" belongs to the line we were just on.
        line = last_line() if kind in ("END", "RPAREN") or tok is None else tok.line
        raise NyanjaError(ny, en, line)

    # --- Expressions -----------------------------------------------------

    def binary_level(next_level, ops):
        def parse_level():
            left = next_level()
            while peek_type() == "OP" and peek().value in ops:
                op_tok = advance()
                right = next_level()
                left = BinaryOp(left, op_tok.value, right, line=op_tok.line)
            return left
        return parse_level

    def parse_unary():
        tok = peek()
        if tok is not None and tok.type == "OP" and tok.value == "-":
            advance()
            return UnaryOp("-", parse_unary(), line=tok.line)
        return parse_primary()

    def parse_primary():
        tok = peek()
        if tok is None:
            raise NyanjaError("Pulogalamu yatha mwadzidzidzi", "Unexpected end of program", last_line())
        if tok.type == "NUMBER":
            advance()
            value = float(tok.value) if "." in tok.value else int(tok.value)
            return Number(value, line=tok.line)
        if tok.type == "STRING":
            advance()
            return String(tok.value[1:-1], line=tok.line)
        if tok.type in ("TRUE", "FALSE"):
            advance()
            return Boolean(tok.type == "TRUE", line=tok.line)
        if tok.type == "ID":
            advance()
            if peek_type() == "LPAREN":
                advance()
                args = []
                if peek_type() != "RPAREN":
                    while True:
                        args.append(parse_expression())
                        if peek_type() == "COMMA":
                            advance()
                        else:
                            break
                expect("RPAREN")
                return Call(tok.value, args, line=tok.line)
            return Variable(tok.value, line=tok.line)
        if tok.type == "LPAREN":
            advance()
            expr = parse_expression()
            expect("RPAREN")
            return expr
        reserved(tok)
        raise NyanjaError(
            f"Sindikumvetsa `{tok.value}` apa",
            f"Unexpected `{tok.value}` in an expression",
            tok.line,
        )

    parse_term = binary_level(parse_unary, MULTIPLICATIVE)
    parse_additive = binary_level(parse_term, ADDITIVE)
    parse_expression = binary_level(parse_additive, COMPARISON)

    # --- Statements ------------------------------------------------------

    def reserved(tok):
        if tok.type in RESERVED_TYPES:
            raise NyanjaError(
                f"Mawu `{tok.value}` sanakonzedwebe",
                f"`{tok.value}` is reserved but not built yet — it's an open issue you could take on",
                tok.line,
            )

    def parse_block():
        expect("LBRACE")
        body = []
        while peek_type() not in ("RBRACE", None):
            body.append(parse_statement())
        expect("RBRACE")
        return body

    def parse_statement():
        tok = peek()
        kind = tok.type

        if kind == "ID" and peek_type(1) == "ASSIGN":
            advance()
            advance()
            value = parse_expression()
            expect("END")
            return Assignment(tok.value, value, line=tok.line)

        if kind == "ID" and peek_type(1) in COMPOUND:
            advance()
            op = COMPOUND[advance().type]
            value = parse_expression()
            expect("END")
            current = Variable(tok.value, line=tok.line)
            return Assignment(tok.value, BinaryOp(current, op, value, line=tok.line), line=tok.line)

        if kind == "PRINT":
            advance()
            expr = parse_expression()
            expect("END")
            return Print(expr, line=tok.line)

        if kind == "RETURN":
            advance()
            expr = parse_expression()
            expect("END")
            return Return(expr, line=tok.line)

        if kind == "FUNCTION":
            advance()
            name = expect("ID").value
            expect("LPAREN")
            params = []
            if peek_type() != "RPAREN":
                while True:
                    params.append(expect("ID").value)
                    if peek_type() == "COMMA":
                        advance()
                    else:
                        break
            expect("RPAREN")
            body = parse_block()
            return Function(name, params, body, line=tok.line)

        if kind == "IF":
            advance()
            condition = parse_expression()
            body = parse_block()
            else_body = None
            if peek_type() == "ELSE":
                advance()
                if peek_type() == "IF":  # zina ngati ... (else if)
                    else_body = [parse_statement()]
                else:
                    else_body = parse_block()
            return If(condition, body, else_body, line=tok.line)

        if kind == "WHILE":
            advance()
            condition = parse_expression()
            body = parse_block()
            return While(condition, body, line=tok.line)

        if kind in ("ID", "NUMBER", "STRING", "LPAREN", "TRUE", "FALSE") or (kind == "OP" and tok.value == "-"):
            expr = parse_expression()
            expect("END")
            return expr

        reserved(tok)
        raise NyanjaError(
            f"Sindikumvetsa `{tok.value}` apa",
            f"Unexpected `{tok.value}` at the start of a statement",
            tok.line,
        )

    program = []
    while peek() is not None:
        program.append(parse_statement())
    return program
