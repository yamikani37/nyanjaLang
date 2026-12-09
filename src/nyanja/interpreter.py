"""Tree-walking interpreter for NyanjaLang.

Scoping works like Python: `ngati` and `pamene` blocks share the scope
around them, and each function call gets its own scope that can read (but
not reassign) globals.

The interpreter also guards against runaway programs, because the web IDE
runs code from strangers on a server with a CPU limit:

* max_steps: how many AST nodes it may evaluate before giving up
* max_depth: how deeply functions may call each other
* the `write` callback may raise NyanjaError to cap output size
"""

from nyanja.errors import NyanjaError
from nyanja.parser import (
    Assignment, BinaryOp, Boolean, Call, Function, If, Number, Print,
    Return, String, UnaryOp, Variable, While,
)

DEFAULT_MAX_STEPS = 1_000_000
DEFAULT_MAX_DEPTH = 100


class Environment:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def get(self, name, line=None):
        env = self
        while env is not None:
            if name in env.vars:
                return env.vars[name]
            env = env.parent
        raise NyanjaError(
            f"Dzina `{name}` silikudziwika",
            f"`{name}` has not been given a value yet",
            line,
        )

    def set(self, name, value):
        self.vars[name] = value


class ReturnSignal(Exception):
    """Internal signal used to finish a function call early."""

    def __init__(self, value):
        self.value = value


def format_value(value):
    """How a value looks when printed with `lembani`."""
    if value is True:
        return "choonadi"
    if value is False:
        return "boza"
    if value is None:
        return "palibe"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def type_name(value):
    if isinstance(value, bool):
        return "choonadi/boza (boolean)"
    if isinstance(value, (int, float)):
        return "nambala (number)"
    if isinstance(value, str):
        return "mawu (text)"
    return "palibe (nothing)"


class Interpreter:
    def __init__(self, write=None, max_steps=DEFAULT_MAX_STEPS, max_depth=DEFAULT_MAX_DEPTH):
        self.global_env = Environment()
        self.functions = {}
        self.write = write or (lambda text: print(text, end=""))
        self.max_steps = max_steps
        self.max_depth = max_depth
        self.steps = 0
        self.depth = 0

    def run(self, program):
        """Run a whole program (a list of statements)."""
        try:
            return self.eval(program)
        except ReturnSignal:
            raise NyanjaError(
                "`bwezera` ingagwiritsidwe ntchito mu nchito yokha",
                "`bwezera` (return) can only be used inside a function",
            )

    def eval(self, node, env=None):
        if env is None:
            env = self.global_env

        if isinstance(node, list):
            result = None
            for stmt in node:
                result = self.eval(stmt, env)
            return result

        self.steps += 1
        if self.max_steps is not None and self.steps > self.max_steps:
            raise NyanjaError(
                "Pulogalamu yatenga nthawi yayitali",
                f"Program took too long — check your pamene loop. "
                f"It may run at most {self.max_steps:,} steps here; "
                f"the `nyanja` command on your computer has no limit",
                node.line,
            )

        method = getattr(self, "eval_" + type(node).__name__, None)
        if method is None:
            raise NyanjaError("Sindikudziwa izi", f"Unknown node {type(node).__name__}", node.line)
        return method(node, env)

    # --- Values ------------------------------------------------------------

    def eval_Number(self, node, env):
        return node.value

    def eval_String(self, node, env):
        return node.value

    def eval_Boolean(self, node, env):
        return node.value

    def eval_Variable(self, node, env):
        return env.get(node.name, node.line)

    # --- Operators -----------------------------------------------------------

    def eval_UnaryOp(self, node, env):
        value = self.eval(node.operand, env)
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise NyanjaError(
                "`-` imafuna nambala",
                f"`-` needs a number, not {type_name(value)}",
                node.line,
            )
        return -value

    def eval_BinaryOp(self, node, env):
        left = self.eval(node.left, env)
        right = self.eval(node.right, env)
        op = node.op

        # "Moni " + 5 joins text, which beginners expect.
        if op == "+" and (isinstance(left, str) or isinstance(right, str)):
            return format_value(left) + format_value(right)

        if op in ("==", "!="):
            same = left == right and type(left) is type(right) or (
                _is_number(left) and _is_number(right) and left == right
            )
            return same if op == "==" else not same

        if not (_is_number(left) and _is_number(right)):
            raise NyanjaError(
                f"`{op}` imafuna manambala",
                f"`{op}` needs two numbers, but got {type_name(left)} and {type_name(right)}",
                node.line,
            )

        if op in ("/", "%") and right == 0:
            raise NyanjaError(
                "Kugawa ndi ziro sikutheka",
                "Division by zero",
                node.line,
            )

        if op == "+":
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op == "/":
            return left / right
        if op == "%":
            return left % right
        if op == "<":
            return left < right
        if op == ">":
            return left > right
        if op == "<=":
            return left <= right
        if op == ">=":
            return left >= right
        raise NyanjaError(f"Operator `{op}` sidziwika", f"Unknown operator `{op}`", node.line)

    # --- Statements ----------------------------------------------------------

    def eval_Assignment(self, node, env):
        value = self.eval(node.value, env)
        env.set(node.name, value)
        return value

    def eval_Print(self, node, env):
        value = self.eval(node.expression, env)
        try:
            self.write(format_value(value) + "\n")
        except NyanjaError as e:
            if e.line is None:
                e.line = node.line
            raise
        return value

    def eval_Return(self, node, env):
        raise ReturnSignal(self.eval(node.expression, env))

    def eval_If(self, node, env):
        if _truthy(self.eval(node.condition, env)):
            return self.eval(node.body, env)
        if node.else_body is not None:
            return self.eval(node.else_body, env)
        return None

    def eval_While(self, node, env):
        while _truthy(self.eval(node.condition, env)):
            self.eval(node.body, env)
        return None

    def eval_Function(self, node, env):
        self.functions[node.name] = node
        return None

    def eval_Call(self, node, env):
        func = self.functions.get(node.name)
        if func is None:
            raise NyanjaError(
                f"Nchito `{node.name}` sinapezeke",
                f"Function `{node.name}` not found",
                node.line,
            )
        if len(node.args) != len(func.params):
            raise NyanjaError(
                f"Nchito `{node.name}` ikuyembekezera {len(func.params)}, mwapereka {len(node.args)}",
                f"`{node.name}` takes {len(func.params)} argument(s) but got {len(node.args)}",
                node.line,
            )

        args = [self.eval(arg, env) for arg in node.args]

        if self.depth >= self.max_depth:
            raise NyanjaError(
                "Nchito zadziitana kwambiri",
                f"Too many nested calls (more than {self.max_depth}) — does `{node.name}` call itself forever?",
                node.line,
            )

        func_env = Environment(self.global_env)
        for param, value in zip(func.params, args):
            func_env.set(param, value)

        self.depth += 1
        try:
            self.eval(func.body, func_env)
        except ReturnSignal as signal:
            return signal.value
        finally:
            self.depth -= 1
        return None


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _truthy(value):
    return value not in (False, None, 0, "")
