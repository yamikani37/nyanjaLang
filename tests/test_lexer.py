import pytest

from nyanja.errors import NyanjaError
from nyanja.lexer import GLOSSES, IMPLEMENTED, KEYWORDS, keyword_table, tokenize


def types(code):
    return [t.type for t in tokenize(code)]


def test_keywords_become_their_token_type():
    assert types("lembani nchito pamene") == ["PRINT", "FUNCTION", "WHILE"]


def test_names_that_start_with_a_keyword_stay_names():
    assert types("ndiyo kalasi_ya") == ["ID", "ID"]


def test_double_equals_is_one_operator():
    toks = tokenize("x == 4")
    assert [(t.type, t.value) for t in toks] == [("ID", "x"), ("OP", "=="), ("NUMBER", "4")]


def test_assign_and_compound_assign():
    assert types("x = 1; x += 2; x -= 1; x *= 3; x /= 2;") == [
        "ID", "ASSIGN", "NUMBER", "END",
        "ID", "PLUS_ASSIGN", "NUMBER", "END",
        "ID", "MINUS_ASSIGN", "NUMBER", "END",
        "ID", "MULT_ASSIGN", "NUMBER", "END",
        "ID", "DIV_ASSIGN", "NUMBER", "END",
    ]


def test_comments_and_whitespace_are_skipped():
    assert types("// moni\n  lembani 1; // tsiku\n") == ["PRINT", "NUMBER", "END"]


def test_tokens_know_their_line_and_column():
    toks = tokenize('x = 1;\n\n  lembani "moni";')
    printed = toks[4]
    assert (printed.type, printed.line, printed.col) == ("PRINT", 3, 3)


def test_unknown_character_is_an_error_with_a_line():
    with pytest.raises(NyanjaError) as err:
        tokenize("x = 1;\ny = 2 @ 3;")
    assert err.value.line == 2
    assert "@" in err.value.en


def test_unterminated_string_is_an_error():
    with pytest.raises(NyanjaError) as err:
        tokenize('lembani "moni;')
    assert err.value.line == 1


def test_every_keyword_has_a_gloss():
    assert set(GLOSSES) == set(KEYWORDS)
    assert IMPLEMENTED <= set(KEYWORDS)


def test_keyword_table_shape():
    table = keyword_table()
    assert len(table) == len(KEYWORDS)
    lembani = next(row for row in table if row["word"] == "lembani")
    assert lembani == {"word": "lembani", "type": "PRINT", "en": "print", "ready": True}
