"""Every example on public/learn.html must print exactly the output shown
under it, within the website's step limit. Keeps the docs honest."""

import html
import re
from pathlib import Path

import pytest

from api import DEFAULT_WEB_MAX_STEPS
from nyanja.runtime import run

PAGE = Path(__file__).resolve().parent.parent / "public" / "learn.html"
PAIR = re.compile(
    r'<pre class="sample" data-example>(.*?)</pre>\s*<pre class="out( error)?" data-output>(.*?)</pre>',
    re.S,
)
EXAMPLES = PAIR.findall(PAGE.read_text(encoding="utf-8"))


def test_page_has_examples():
    assert len(EXAMPLES) >= 6


@pytest.mark.parametrize("code,is_error,expected", EXAMPLES, ids=[f"example-{i + 1}" for i in range(len(EXAMPLES))])
def test_learn_example_output(code, is_error, expected):
    result = run(html.unescape(code), max_steps=DEFAULT_WEB_MAX_STEPS)
    expected = html.unescape(expected)
    if is_error:
        assert result.errors == expected
    else:
        assert result.errors == ""
        assert result.output == expected + "\n"
