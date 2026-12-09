import pytest

from nyanja.errors import NyanjaError
from nyanja.lexer import tokenize
from nyanja.parser import (
    Assignment, BinaryOp, Boolean, Call, Function, If, Number, Print, Return,
    String, UnaryOp, Variable, While,
)


def parse(code):
    from nyanja.parser import parse as _parse
    return _parse(tokenize(code))


def test_assignment():
    assert parse("x = 5;") == [Assignment("x", Number(5))]


def test_multiplication_binds_tighter_than_addition():
    (stmt,) = parse("lembani 1 + 2 * 3;")
    assert stmt == Print(BinaryOp(Number(1), "+", BinaryOp(Number(2), "*", Number(3))))


def test_comparison_binds_loosest():
    (stmt,) = parse("x = a + 1 < b * 2;")
    assert stmt.value.op == "<"
    assert stmt.value.left.op == "+"
    assert stmt.value.right.op == "*"


def test_addition_is_left_associative():
    (stmt,) = parse("x = 10 - 4 - 3;")
    assert stmt.value == BinaryOp(BinaryOp(Number(10), "-", Number(4)), "-", Number(3))


def test_parentheses_and_unary_minus():
    (stmt,) = parse("x = -(1 + 2);")
    assert stmt.value == UnaryOp("-", BinaryOp(Number(1), "+", Number(2)))


def test_compound_assignment_expands():
    (stmt,) = parse("x += 2;")
    assert stmt == Assignment("x", BinaryOp(Variable("x"), "+", Number(2)))


def test_literals():
    (stmt,) = parse('x = "moni";')
    assert stmt.value == String("moni")
    (stmt,) = parse("x = boza;")
    assert stmt.value == Boolean(False)


def test_function_and_call():
    func, call = parse("nchito f(a, b) { bwezera a; } f(1, 2);")
    assert func == Function("f", ["a", "b"], [Return(Variable("a"))])
    assert call == Call("f", [Number(1), Number(2)])


def test_if_else_and_else_if():
    (stmt,) = parse("ngati x { lembani 1; } zina ngati y { lembani 2; } zina { lembani 3; }")
    assert isinstance(stmt, If)
    nested = stmt.else_body[0]
    assert isinstance(nested, If)
    assert nested.else_body == [Print(Number(3))]


def test_while():
    (stmt,) = parse("pamene x < 3 { x = x + 1; }")
    assert isinstance(stmt, While)
    assert stmt.condition.op == "<"


def test_nodes_carry_line_numbers():
    stmts = parse("x = 1;\n\nlembani x;")
    assert [s.line for s in stmts] == [1, 3]


def test_missing_semicolon_reports_the_line_it_belongs_to():
    with pytest.raises(NyanjaError) as err:
        parse("x = 1;\nlembani x\ny = 2;")
    assert err.value.line == 2
    assert "`;`" in err.value.en


def test_missing_closing_brace():
    with pytest.raises(NyanjaError) as err:
        parse("pamene x { lembani x;")
    assert "`}`" in err.value.en


def test_reserved_keyword_points_to_issues():
    with pytest.raises(NyanjaError) as err:
        parse("pamene x { chokani; }")
    assert "not built yet" in err.value.en
