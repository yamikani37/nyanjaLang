from nyanja.runtime import run


def out(code):
    result = run(code)
    assert result.errors == "", result.errors
    return result.output


def err(code, **limits):
    result = run(code, **limits)
    assert result.errors, f"expected an error, got output {result.output!r}"
    return result


def test_print_numbers_text_and_booleans():
    assert out('lembani 3; lembani "moni"; lembani choonadi; lembani boza;') == "3\nmoni\nchoonadi\nboza\n"


def test_arithmetic_and_precedence():
    assert out("lembani 1 + 2 * 3; lembani (1 + 2) * 3; lembani 7 / 2; lembani 8 / 2; lembani 7 % 3;") == "7\n9\n3.5\n4\n1\n"


def test_text_joins_with_numbers():
    assert out('lembani "n = " + 5;') == "n = 5\n"


def test_while_updates_outer_variable():
    assert out("x = 1; pamene x < 4 { lembani x; x = x + 1; }") == "1\n2\n3\n"


def test_if_else():
    assert out('x = 4; ngati x == 4 { lembani "inde"; } zina { lembani "ayi"; }') == "inde\n"
    assert out('x = 5; ngati x == 4 { lembani "inde"; } zina { lembani "ayi"; }') == "ayi\n"


def test_functions_return_values_and_recurse():
    code = "nchito f(n) { ngati n <= 1 { bwezera 1; } bwezera n * f(n - 1); } lembani f(5);"
    assert out(code) == "120\n"


def test_function_scope_is_local():
    code = "x = 1; nchito f() { x = 99; bwezera x; } lembani f(); lembani x;"
    assert out(code) == "99\n1\n"


def test_function_can_read_globals():
    assert out("y = 7; nchito f() { bwezera y; } lembani f();") == "7\n"


def test_function_without_return_gives_palibe():
    assert out("nchito f() { x = 1; } lembani f();") == "palibe\n"


def test_unknown_variable_error_has_line():
    result = err("x = 1;\nlembani y;")
    assert result.line == 2
    assert "`y`" in result.errors


def test_division_by_zero():
    assert "Division by zero" in err("lembani 1 / 0;").errors


def test_type_error_is_friendly():
    assert "needs two numbers" in err('lembani "a" * 2;').errors


def test_wrong_argument_count():
    assert "takes 1 argument" in err("nchito f(a) { bwezera a; } f(1, 2);").errors


def test_return_outside_function():
    assert "inside a function" in err("bwezera 1;").errors


def test_infinite_loop_is_stopped_with_friendly_error():
    result = err("x = 0;\npamene choonadi { x = x + 1; }", max_steps=10_000)
    assert "Program took too long" in result.errors
    assert "Pulogalamu yatenga nthawi yayitali" in result.errors


def test_default_step_limit_stops_infinite_loop():
    assert "took too long" in err("pamene 1 { }").errors


def test_runaway_recursion_is_stopped():
    result = err("nchito f(n) { bwezera f(n + 1); } f(1);")
    assert "Too many nested calls" in result.errors


def test_output_is_capped():
    result = err('pamene 1 { lembani "aaaaaaaaaa"; }', max_output=1000)
    assert "Output is longer than" in result.errors
    assert len(result.output) <= 1000
    assert result.line == 1
