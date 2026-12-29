"""Plant one small mistake of the kind people make when they turn a formula into code.

A fault is addressed by its position in the syntax tree, so every process can plant the same one.
Files on disk are never changed.
"""
from __future__ import annotations

import ast
import copy
import random
from dataclasses import asdict, dataclass

from .source import inner_statements, is_extra

SWAP_CALLS = {
    "sum": "mean", "mean": "median", "median": "mean", "nansum": "nanmean", "nanmean": "nanmedian", "std": "var", "var": "std",
    "nanstd": "nanvar", "nanvar": "nanstd", "max": "min", "min": "max", "nanmax": "nanmin", "nanmin": "nanmax",
    "maximum": "minimum", "minimum": "maximum",
    "sin": "cos", "cos": "sin", "arcsin": "arccos", "arccos": "arcsin", "sinh": "cosh", "cosh": "sinh",
    "log": "log10", "log10": "log", "log2": "log", "floor": "ceil", "ceil": "floor", "argmax": "argmin", "argmin": "argmax",
}
STATISTIC = {"sum", "mean", "median", "std", "var", "nansum", "nanmean", "nanstd", "nanvar", "max", "min", "nanmax", "nanmin"}
DROP_CALLS = {"radians": "unit", "deg2rad": "unit", "degrees": "unit", "rad2deg": "unit", "sqrt": "function", "abs": "function", "absolute": "function", "fabs": "function", "square": "function"}
UNIT_FACTORS = {3.6, 1000, 1000.0, 3600, 86400, 60, 100, 100.0, 1e6, 1e-3, 1e-6, 1e3, 24}
FLIP = {ast.Lt: ast.GtE, ast.LtE: ast.Gt, ast.Gt: ast.LtE, ast.GtE: ast.Lt}


@dataclass(frozen=True)
class Fault:
    function: str  # key of the function
    node: int  # position in ast.walk order of the function
    action: str
    kind: str
    line: int
    before: str
    after: str

    def as_dict(self) -> dict:
        return asdict(self)


def _swap_digits(value: float) -> float | None:
    """The most common typing mistake: two neighbouring digits in the wrong order."""
    text = repr(value)
    if "e" in text or "E" in text:
        return None
    digits = [i for i, c in enumerate(text) if c.isdigit()]
    for i, j in reversed(list(zip(digits, digits[1:]))):
        if text[i] != text[j] and not (i == digits[0] and text[j] == "0"):
            new = list(text)
            new[i], new[j] = new[j], new[i]
            changed = type(value)("".join(new))
            if abs(changed - value) >= 0.001 * abs(value):
                return changed
    return None


def _is_text(node: ast.AST) -> bool:
    if isinstance(node, ast.BinOp):
        return _is_text(node.left) or _is_text(node.right)
    return isinstance(node, ast.JoinedStr) or (isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)))


def _slip(value: float) -> float:
    """The mistake for numbers without two digits to swap: a lost zero, the next number, a moved decimal point."""
    if isinstance(value, float):
        return value * 10
    return value // 10 if value % 10 == 0 else value + 1


def _skip(func: ast.FunctionDef) -> set[int]:
    """Error handling, type checks, text and the docstring are not formulas."""
    skipped: set[int] = set()
    nodes: list[ast.AST] = list(func.decorator_list) + [func.args] + ([func.returns] if func.returns else [])
    for node in ast.walk(func):
        if isinstance(node, (ast.Raise, ast.Assert, ast.JoinedStr, ast.Import, ast.ImportFrom, ast.Lambda)):
            nodes.append(node)
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node is not func:
            nodes.append(node)
        elif isinstance(node, ast.AnnAssign) and node.annotation:
            nodes.append(node.annotation)
        elif isinstance(node, ast.If) and any(isinstance(n, ast.Raise) for n in node.body):
            nodes.append(node.test)
        elif isinstance(node, ast.match_case):
            nodes.append(node.pattern)
        elif isinstance(node, ast.BinOp) and _is_text(node):
            nodes.append(node)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow) and isinstance(node.right, ast.Constant):
            nodes.append(node.right)  # changed together with the power
        elif isinstance(node, ast.Call):
            name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
            if name in {"isinstance", "issubclass", "hasattr", "getattr", "warn", "print", "format", "len", "reshape", "zeros", "ones", "empty", "range"}:
                nodes.append(node)
    for node in nodes:
        skipped |= {id(n) for n in ast.walk(node)}
    return skipped


def _actions(node: ast.AST) -> list[tuple[str, str]]:
    """(action, kind) pairs that can be applied to this node."""
    if isinstance(node, ast.BinOp):
        op = type(node.op)
        if op in (ast.Add, ast.Sub):
            return [("flip_operator", "sign"), ("drop_right", "missing term")]
        if op in (ast.Mult, ast.Div):
            unit = any(isinstance(s, ast.Constant) and s.value in UNIT_FACTORS for s in (node.left, node.right))
            return [("drop_constant", "unit"), ("flip_operator", "unit")] if unit else [("flip_operator", "operator"), ("drop_right", "missing term")]
        if op is ast.Pow and isinstance(node.right, ast.Constant) and isinstance(node.right.value, (int, float)):
            return [("exponent", "exponent")]
    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub) and not isinstance(node.operand, ast.Constant):
        return [("drop_minus", "sign")]
    elif isinstance(node, ast.Constant) and type(node.value) in (int, float) and node.value not in (0, 1, 2, -1, 0.0, 1.0, 2.0):
        return [("swap_digits", "constant")] if _swap_digits(node.value) is not None else [("slip", "constant")]
    elif isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in FLIP:
        return [("flip_compare", "condition")]
    elif isinstance(node, ast.Call):
        name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
        out = []
        if name in SWAP_CALLS and (node.args or isinstance(node.func, ast.Attribute)):
            out.append(("swap_call", "statistic" if name in STATISTIC else "function"))
        if name in DROP_CALLS and len(node.args) == 1:
            out.append(("drop_call", DROP_CALLS[name]))
        if len(node.args) >= 2 and all(isinstance(a, ast.Name) for a in node.args[:2]) and node.args[0].id != node.args[1].id:
            out.append(("swap_arguments", "arguments"))
        if any(k.arg == "ddof" and isinstance(k.value, ast.Constant) for k in node.keywords):
            out.append(("ddof", "statistic"))
        return out
    return []


def _apply(node: ast.AST, action: str) -> ast.AST:
    if action == "flip_operator":
        node.op = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult}[type(node.op)]()
    elif action == "drop_right":
        return node.left
    elif action == "drop_constant":
        return node.right if isinstance(node.left, ast.Constant) and isinstance(node.op, ast.Mult) else node.left
    elif action == "exponent":
        node.right = ast.Constant(node.right.value + 1 if isinstance(node.right.value, int) or node.right.value >= 1 else round(node.right.value * 2, 12))
    elif action == "drop_minus":
        return node.operand
    elif action == "swap_digits":
        node.value = _swap_digits(node.value)
    elif action == "slip":
        node.value = _slip(node.value)
    elif action == "flip_compare":
        node.ops = [FLIP[type(node.ops[0])]()]
    elif action == "swap_call":
        if isinstance(node.func, ast.Attribute):
            node.func.attr = SWAP_CALLS[node.func.attr]
        else:
            node.func.id = SWAP_CALLS[node.func.id]
    elif action == "drop_call":
        return node.args[0]
    elif action == "swap_arguments":
        node.args[0], node.args[1] = node.args[1], node.args[0]
    elif action == "ddof":
        for keyword in node.keywords:
            if keyword.arg == "ddof":
                keyword.value = ast.Constant(0 if keyword.value.value else 1)
    return node


class _Replace(ast.NodeTransformer):
    def __init__(self, target: ast.AST, new: ast.AST):
        self.target, self.new = target, new

    def visit(self, node: ast.AST) -> ast.AST:
        return self.new if node is self.target else super().generic_visit(node)


def _text(node: ast.AST) -> str:
    text = " ".join(ast.unparse(node).split())
    return text if len(text) <= 90 else text[:87] + "..."


def find_function(tree: ast.Module, qualname: str) -> ast.FunctionDef:
    """The last definition with this name, as Python would use."""
    parts = qualname.split(".")
    found: ast.AST | None = None

    def search(body: list[ast.stmt], names: list[str]) -> None:
        nonlocal found
        for node in body:
            if isinstance(node, (ast.If, ast.Try)):
                search(inner_statements(node), names)
            elif isinstance(node, ast.ClassDef) and len(names) > 1 and node.name == names[0]:
                search(node.body, names[1:])
            elif isinstance(node, ast.FunctionDef) and len(names) == 1 and node.name == names[0] and not is_extra(node):
                found = node

    search(tree.body, parts)
    if found is None:
        raise KeyError(qualname)
    return found


def candidates(source: str, key: str) -> list[Fault]:
    """Every fault that can be planted in one function."""
    qualname = key.split(":", 1)[1]
    func = find_function(ast.parse(source), qualname)
    skipped = _skip(func)
    found = []
    for index, node in enumerate(ast.walk(func)):
        if id(node) in skipped:
            continue
        for action, kind in _actions(node):
            before = _text(node)
            after = _text(_apply(copy.deepcopy(node), action))
            if before != after:
                found.append(Fault(key, index, action, kind, node.lineno, before, after))
    return found


def choose(faults: list[Fault], seed: int = 0) -> list[Fault]:
    """A repeatable order that visits every kind of mistake before it repeats one."""
    rng = random.Random(f"{seed}:{faults[0].function}" if faults else seed)
    groups: dict[str, list[Fault]] = {}
    for fault in faults:
        groups.setdefault(fault.kind, []).append(fault)
    for group in groups.values():
        rng.shuffle(group)
    order = sorted(groups)
    rng.shuffle(order)
    mixed = []
    while any(groups.values()):
        for kind in order:
            if groups[kind]:
                mixed.append(groups[kind].pop())
    return mixed


def plant(tree: ast.Module, fault: Fault, marker: str | None = None) -> ast.Module:
    """Put the mistake into the tree. ``marker`` names a function that gets the wrong value and passes it on."""
    func = find_function(tree, fault.function.split(":", 1)[1])
    node = next(n for i, n in enumerate(ast.walk(func)) if i == fault.node)
    new = _apply(node, fault.action)
    if marker:
        new = ast.copy_location(ast.Call(ast.Name(marker, ast.Load()), [new], []), node)
    if new is not node:
        _Replace(node, new).visit(func)
    return ast.fix_missing_locations(tree)
