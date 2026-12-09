"""One function to run NyanjaLang source and collect what it printed."""

import sys
import time
from dataclasses import dataclass

from nyanja.errors import NyanjaError
from nyanja.interpreter import DEFAULT_MAX_DEPTH, DEFAULT_MAX_STEPS, Interpreter
from nyanja.lexer import tokenize
from nyanja.parser import parse

MAX_OUTPUT_BYTES = 64 * 1024


@dataclass
class RunResult:
    output: str
    errors: str
    line: object  # int line of the error, or None
    ms: int

    @property
    def ok(self):
        return not self.errors


def run(code, max_steps=DEFAULT_MAX_STEPS, max_depth=DEFAULT_MAX_DEPTH, max_output=MAX_OUTPUT_BYTES):
    """Run `code` and return a RunResult. Never raises for mistakes in user code."""
    chunks = []
    size = 0

    def write(text):
        nonlocal size
        size += len(text.encode("utf-8"))
        if max_output is not None and size > max_output:
            raise NyanjaError(
                "Zotsatira zachuluka kwambiri",
                f"Output is longer than {max_output // 1024} KB — is a loop printing forever?",
            )
        chunks.append(text)

    start = time.perf_counter()
    errors = ""
    line = None
    try:
        program = parse(tokenize(code))
        Interpreter(write=write, max_steps=max_steps, max_depth=max_depth).run(program)
    except NyanjaError as e:
        errors, line = str(e), e.line
    except RecursionError:
        errors = str(NyanjaError("Pulogalamu yazama kwambiri", "Program nests too deeply"))
    ms = round((time.perf_counter() - start) * 1000)
    return RunResult("".join(chunks), errors, line, ms)


def execute_nyanja_code(code, output_stream=sys.stdout, error_stream=sys.stderr):
    """Older API kept for compatibility: writes output and errors to streams."""
    result = run(code)
    output_stream.write(result.output)
    if result.errors:
        error_stream.write(result.errors + "\n")
    return result
