"""Find tests that recompute the expected value with the same formula as the code.

Such a test cannot show that the formula is wrong: a mistake in the code is repeated in the test.
The check is static. Variable names, the order of terms and intermediate variables do not matter.
"""
from __future__ import annotations

import ast
import math
import re

TRANSPARENT = {"float", "asarray", "array", "float64", "float32", "atleast_1d", "asanyarray", "copy", "to_numpy", "squeeze"}
MATH = {
    "sum", "mean", "median", "std", "var", "min", "max", "sqrt", "exp", "log", "log10", "log2", "log1p", "expm1",
    "sin", "cos", "tan", "arcsin", "arccos", "arctan", "arctan2", "asin", "acos", "atan", "atan2", "sinh", "cosh",
    "tanh", "abs", "radians", "degrees", "deg2rad", "rad2deg", "cumsum", "diff", "prod", "dot", "floor", "ceil",
}
ALIAS = {
    "absolute": "abs", "fabs": "abs", "nansum": "sum", "nanmean": "mean", "nanstd": "std", "nanvar": "var", "fsum": "sum",
    "amin": "min", "amax": "max", "arcsin": "asin", "arccos": "acos", "arctan": "atan", "arctan2": "atan2",
    "radians": "deg2rad", "degrees": "rad2deg",
}
CONSTANTS = {"pi": math.pi, "e": math.e}
PLAIN = {"sum", "mul", "div", "pow", "neg"}  # additions, products and so on


def _num(value: float) -> str:
    return f"{value:.8g}"


def _signed(node: ast.expr) -> tuple[int, ast.expr]:
    """Moves a minus sign to the front, so that ``-y / 3`` and ``-(y / 3)`` are the same."""
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        sign, inner = _signed(node.operand)
        return (-sign if isinstance(node.op, ast.USub) else sign), inner
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Mult, ast.Div)):
        left_sign, left = _signed(node.left)
        right_sign, right = _signed(node.right)
        if left is not node.left or right is not node.right:
            return left_sign * right_sign, ast.BinOp(left, node.op, right)
    return 1, node


class _Norm:
    """Turns an expression into a text form that ignores names, order of terms and helper variables."""

    def __init__(self, env: dict[str, ast.expr], known: set[str] | None = None):
        self.env = env
        self.known = known  # numbers of the formula we look for; every other number is an input value
        self.found: set[str] = set()
        self.depth = 0

    def _keep(self, text: str) -> str:
        if _size(text) >= 2:
            self.found.add(text)
        return text

    def __call__(self, node: ast.AST | None) -> str:
        if node is None:
            return "v"
        self.depth += 1
        try:
            if self.depth > 60:
                return "v"
            return self._norm(node)
        finally:
            self.depth -= 1

    def _norm(self, node: ast.AST) -> str:
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                text = _num(node.value)
                return text if self.known is None or text in self.known else "v"
            return "v"
        if isinstance(node, ast.Name):
            source = self.env.get(node.id)
            if source is not None:
                self.env = {k: v for k, v in self.env.items() if k != node.id} | {node.id: None}
                text = self(source)
                self.env[node.id] = source
                return text
            return "v"
        if isinstance(node, ast.Attribute):
            return _num(CONSTANTS[node.attr]) if node.attr in CONSTANTS else "v"
        if isinstance(node, (ast.UnaryOp, ast.BinOp)):
            sign, inner = _signed(node)
            if sign < 0 and isinstance(inner, ast.BinOp) and isinstance(inner.op, (ast.Add, ast.Sub)):
                return self._keep("sum(" + ",".join(sorted(self._terms(inner, -1))) + ")")
            if inner is not node:
                return f"neg({self(inner)})" if sign < 0 else self(inner)
        if isinstance(node, ast.BinOp):
            return self._binop(node)
        if isinstance(node, ast.Call):
            return self._call(node)
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.expr):
                self(child)
        return "v"

    def _binop(self, node: ast.BinOp) -> str:
        op = type(node.op)
        if op in (ast.Add, ast.Sub):
            return self._keep("sum(" + ",".join(sorted(self._terms(node, 1))) + ")")
        if op is ast.Mult:
            return self._keep("mul(" + ",".join(sorted(self._factors(node))) + ")")
        name = {ast.Div: "div", ast.Pow: "pow", ast.FloorDiv: "floordiv", ast.Mod: "mod", ast.MatMult: "matmul"}.get(op)
        left, right = self(node.left), self(node.right)
        return self._keep(f"{name}({left},{right})") if name else "v"

    def _terms(self, node: ast.expr, sign: int) -> list[str]:
        if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
            right = sign if isinstance(node.op, ast.Add) else -sign
            return self._terms(node.left, sign) + self._terms(node.right, right)
        own, inner = _signed(node)
        if isinstance(inner, ast.BinOp) and isinstance(inner.op, (ast.Add, ast.Sub)):
            return self._terms(inner, sign * own)
        text, positive = self(inner), sign * own > 0
        if text.startswith("neg("):  # a named number that is negative
            text, positive = text[4:-1], not positive
        return [("+" if positive else "-") + text]

    def _factors(self, node: ast.expr) -> list[str]:
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            return self._factors(node.left) + self._factors(node.right)
        return [self(node)]

    def _call(self, node: ast.Call) -> str:
        func = node.func
        name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
        args = list(node.args)
        is_method = isinstance(func, ast.Attribute) and not (
            isinstance(func.value, ast.Name) and func.value.id in {"np", "numpy", "math", "scipy", "xp", "jnp", "cp"}
        )
        if is_method and not args and name in MATH:
            args = [func.value]
        if name in TRANSPARENT:
            return self(args[0] if args else getattr(func, "value", None))
        if name in {"power", "pow"} and len(args) == 2:
            return self._keep(f"pow({self(args[0])},{self(args[1])})")
        if name == "square" and args:
            return self._keep(f"pow({self(args[0])},2)")
        name = ALIAS.get(name, name)
        parts = [self(a) for a in args]
        for keyword in node.keywords:
            self(keyword.value)
        if name in MATH or name in ALIAS.values():
            return self._keep(f"{name}({','.join(parts[:2])})")
        return "v"


def _assignments(func: ast.AST) -> dict[str, ast.expr]:
    seen: dict[str, ast.expr] = {}
    count: dict[str, int] = {}
    for node in ast.walk(func):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            seen[name] = node.value
            count[name] = count.get(name, 0) + 1
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
            count[node.target.id] = count.get(node.target.id, 0) + 2
    return {k: v for k, v in seen.items() if count[k] == 1}


def named_numbers(tree: ast.Module) -> dict[str, ast.expr]:
    """Names that stand for one number in the whole file, such as ``SLOPE: float = 0.31``."""
    values: dict[str, list[ast.expr | None]] = {}
    for node in tree.body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, (ast.AnnAssign, ast.AugAssign)) else []
        for target in targets:
            if isinstance(target, ast.Name):
                values.setdefault(target.id, []).append(None if isinstance(node, ast.AugAssign) else node.value)
    parts = (ast.BinOp, ast.UnaryOp, ast.operator, ast.unaryop)
    number = lambda n: isinstance(n, parts) or (isinstance(n, ast.Constant) and type(n.value) in (int, float))
    return {k: v[0] for k, v in values.items() if len(v) == 1 and v[0] is not None and all(number(n) for n in ast.walk(v[0]))}


def _outside(func: ast.AST, numbers: dict[str, ast.expr]) -> dict[str, ast.expr]:
    """The named numbers that a function uses and does not hide behind an own variable."""
    own = {n.arg for n in ast.walk(func) if isinstance(n, ast.arg)}
    own |= {n.id for n in ast.walk(func) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    used = {n.id for n in ast.walk(func) if isinstance(n, ast.Name)} - own
    return {name: numbers[name] for name in used & numbers.keys()}


def constants(func: ast.AST, numbers: dict[str, ast.expr] | None = None) -> set[str]:
    """The numbers written in a function, also those that have a name in its file."""
    signature = getattr(func, "args", None)
    own = [func] if signature is None else [*func.body, *signature.defaults, *filter(None, signature.kw_defaults)]  # without decorators and type hints
    places = [*own, *_outside(func, numbers or {}).values()]
    return {_num(n.value) for place in places for n in ast.walk(place) if isinstance(n, ast.Constant) and type(n.value) in (int, float)}


def formulas(func: ast.AST, known: set[str] | None = None, numbers: dict[str, ast.expr] | None = None, places: list[ast.stmt] | None = None) -> set[str]:
    """All arithmetic sub-expressions of a function, or of some of its lines, with at least two operations.

    With ``known`` every number outside that set counts as an input, so that ``17.67 * 20 / (20 + 243.5)``
    is the same formula as ``17.67 * t / (t + 243.5)``.
    """
    env = _outside(func, numbers or {}) | _assignments(func)
    norm = _Norm(env, known)
    for place in places or [func]:
        for node in ast.walk(place):
            if isinstance(node, (ast.BinOp, ast.Call, ast.UnaryOp)):
                norm(node)
    return norm.found


def _size(text: str) -> int:
    """The number of operations. The minus of ``m**-3`` belongs to the number."""
    return text.count("(") - len(re.findall(r"neg\((?=\d)", text))


def _telling(text: str, min_size: int) -> bool:
    """``a * b + c`` without a number or a function is in every unit conversion, so it needs one operation more."""
    special = re.search(r"\d", text) or set(re.findall(r"[a-z]\w*(?=\()", text)) - PLAIN
    return _size(text) >= (min_size if special else max(min_size, 3))


def _callable_name(node: ast.Call) -> str:
    return node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")


class _Tests:
    """The tests of one file, together with the helpers and constants they use."""

    def __init__(self, source: str):
        tree = ast.parse(source)
        self.funcs = {n.name: n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        self.calls = {name: {_callable_name(c) for c in ast.walk(node) if isinstance(c, ast.Call)} for name, node in self.funcs.items()}
        self.names = {
            name: {n.id for n in ast.walk(node) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)}
            for name, node in self.funcs.items()
        }
        module_level = [n for n in tree.body if isinstance(n, ast.Assign)]
        self.values = {t.id: n for n in module_level for t in n.targets if isinstance(t, ast.Name)}
        self.numbers = named_numbers(tree)

    def reach(self, name: str) -> set[str]:
        seen: set[str] = set()
        todo = [name]
        while todo:
            current = todo.pop()
            if current not in seen:
                seen.add(current)
                todo += [c for c in self.calls[current] | self.names[current] if c in self.funcs]
        return seen

    def uses(self, name: str) -> set[str]:
        return set().union(*(self.calls[r] | self.names[r] for r in self.reach(name)))


def mentioned_functions(test_source: str, names: set[str]) -> dict[str, set[str]]:
    """Which of the package's functions each test mentions, directly or through helpers."""
    tests = _Tests(test_source)
    return {name: tests.uses(name) & names for name in tests.funcs if name.startswith("test")}


def code_formulas(code: dict[str, ast.AST], numbers: dict[str, dict[str, ast.expr]] | None = None) -> dict[str, tuple[set[str], set[str]]]:
    """The formulas and the numbers of each function that has a formula.

    ``code`` maps names to function definitions, ``numbers`` maps the same names to the named numbers of their files.
    """
    outside = numbers or {}
    # Only the lines of the function count, not its decorators and type hints: those often hold units such as ``u.m**-3``.
    wanted = {name: (formulas(func, None, outside.get(name), getattr(func, "body", None)), constants(func, outside.get(name))) for name, func in code.items()}
    return {name: pair for name, pair in wanted.items() if pair[0]}


def repeated_formulas(
    test_source: str, wanted: dict[str, tuple[set[str], set[str]]], names: dict[str, str] | None = None, min_size: int = 2
) -> dict[str, dict[str, list[str]]]:
    """For each test: which package functions it checks with that function's own formula.

    ``wanted`` comes from ``code_formulas``, and ``names`` says by which name a test uses a function if that is not its key.
    A match needs one shared sub-expression with at least ``min_size`` operations.
    """
    tests = _Tests(test_source)
    cache: dict[tuple[str, str], set[str]] = {}

    def have(part: str, target: str) -> set[str]:
        if (part, target) not in cache:
            node = tests.funcs.get(part) or tests.values[part]
            cache[part, target] = formulas(node, wanted[target][1], tests.numbers)
        return cache[part, target]

    result: dict[str, dict[str, list[str]]] = {}
    for name in tests.funcs:
        if not name.startswith("test"):
            continue
        used = tests.uses(name)
        parts = tests.reach(name) | {u for u in used if u in tests.values}
        for target in wanted:
            if (names or {}).get(target, target) not in used:
                continue
            found = set().union(*(have(part, target) for part in parts))
            shared = sorted((s for s in found & wanted[target][0] if _telling(s, min_size)), key=lambda s: (-_size(s), s))
            if shared:
                result.setdefault(name, {})[target] = shared
    return result
