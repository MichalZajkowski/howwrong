"""Find the functions of a package without importing it."""
from __future__ import annotations

import ast
import importlib.util
import sys
from dataclasses import dataclass, field
from pathlib import Path

SKIP_DIRS = {"tests", "test", "testing", "__pycache__", "_vendor", "vendor", "externals", "extern", "examples", "docs", "benchmarks"}
SKIP_FILES = {"conftest.py", "setup.py", "_version.py", "version.py", "__main__.py"}
COMPILED = {"jit", "njit", "vectorize", "guvectorize", "stencil", "cfunc"}


@dataclass
class Function:
    key: str  # "package.module:Class.method"
    module: str
    qualname: str
    file: str
    line: int
    end_line: int
    has_doc: bool
    compiled: bool
    returns: int
    is_generator: bool = False
    first_body_line: int = 0

    @property
    def name(self) -> str:
        return self.qualname.rsplit(".", 1)[-1]


@dataclass
class Package:
    name: str
    root: Path  # directory that must be on sys.path
    path: Path  # package directory or single module file
    functions: dict[str, Function] = field(default_factory=dict)
    modules: dict[str, str] = field(default_factory=dict)  # module name -> file


def locate(target: str) -> Package:
    """Accepts an import name ("thermofeel") or a path ("src/thermofeel")."""
    path = Path(target)
    if path.exists() and (path.is_dir() and any(path.glob("*.py")) or path.suffix == ".py"):
        path = path.resolve()
        top = path
        while (top.parent / "__init__.py").exists():
            top = top.parent
        name = top.stem if top.suffix == ".py" else top.name
        return Package(name, top.parent, path)
    if "" not in sys.path:
        sys.path.insert(0, "")
    try:
        spec = importlib.util.find_spec(target)
    except (ImportError, ValueError) as error:
        raise SystemExit(f"howwrong: cannot find the package {target!r}: {error}") from None
    if spec is None:
        raise SystemExit(f"howwrong: cannot find the package {target!r}. Install it in this environment or give its path.")
    if spec.submodule_search_locations:
        path = Path(next(iter(spec.submodule_search_locations))).resolve()
    elif spec.origin and spec.origin.endswith(".py"):
        path = Path(spec.origin).resolve()
    else:
        raise SystemExit(f"howwrong: {target!r} is a compiled module, only Python source can be checked.")
    depth = target.count(".") + 1
    root = path
    for _ in range(depth):
        root = root.parent
    return Package(target.split(".")[0], root, path)


def _own_nodes(func: ast.AST):
    """Nodes of a function body without nested functions, classes and lambdas."""
    todo = list(ast.iter_child_nodes(func))
    while todo:
        node = todo.pop()
        yield node
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            todo.extend(ast.iter_child_nodes(node))


def inner_statements(node: ast.AST) -> list[ast.stmt]:
    """Everything that ``if`` and ``try`` blocks at module or class level can define."""
    if isinstance(node, ast.If):
        return node.body + node.orelse
    if isinstance(node, ast.Try):
        return node.body + [s for handler in node.handlers for s in handler.body] + node.orelse + node.finalbody
    return []


def is_extra(func: ast.FunctionDef) -> bool:
    """Typing overloads and property setters share a name with the function that does the work."""
    names = [ast.unparse(d).split("(")[0].rsplit(".", 1)[-1] for d in func.decorator_list]
    return bool({"overload", "setter", "deleter"} & set(names))


def own_returns(func: ast.AST) -> list[ast.Return]:
    return [n for n in _own_nodes(func) if isinstance(n, ast.Return) and n.value is not None]


def _is_compiler(node: ast.expr) -> bool:
    """``njit``, ``numba.jit(...)`` or ``jax.jit``, but not ``np.vectorize``, which still runs Python."""
    text = ast.unparse(node.func if isinstance(node, ast.Call) else node)
    owner, _, name = text.rpartition(".")
    return name in COMPILED and owner not in {"np", "numpy"}


def _compiled_later(tree: ast.Module) -> set[str]:
    """Functions compiled by a call such as ``fast = njit(slow)``."""
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and _is_compiler(n)]
    calls += [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Call) and _is_compiler(n.func)]
    return {a.id for c in calls for a in c.args if isinstance(a, ast.Name)}


def functions_in(source: str, module: str, file: str) -> list[Function]:
    found: list[Function] = []
    tree = ast.parse(source)
    later = _compiled_later(tree)

    def visit(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                visit(node.body, f"{prefix}{node.name}.")
            elif isinstance(node, (ast.If, ast.Try)):
                visit(inner_statements(node), prefix)
            elif isinstance(node, ast.FunctionDef):
                if is_extra(node):
                    continue
                found.append(
                    Function(
                        key=f"{module}:{prefix}{node.name}",
                        module=module,
                        qualname=f"{prefix}{node.name}",
                        file=file,
                        line=node.lineno,
                        end_line=node.end_lineno or node.lineno,
                        has_doc=ast.get_docstring(node) is not None,
                        compiled=node.name in later or any(_is_compiler(part) for d in node.decorator_list for part in ast.walk(d) if isinstance(part, (ast.Call, ast.Name, ast.Attribute))),
                        returns=len(own_returns(node)),
                        is_generator=any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in _own_nodes(node)),
                        first_body_line=node.body[0].lineno,
                    )
                )

    visit(tree.body, "")
    return found


def scan(package: Package) -> Package:
    files = [package.path] if package.path.suffix == ".py" else sorted(package.path.rglob("*.py"))
    for file in files:
        relative = file.relative_to(package.root)
        if file.name in SKIP_FILES or SKIP_DIRS & set(relative.parts[1:-1]) or file.name.startswith("test_"):
            continue
        parts = list(relative.with_suffix("").parts)
        if parts[-1] == "__init__":
            parts.pop()
        module = ".".join(parts)
        try:
            source = file.read_text(encoding="utf-8")
            functions = functions_in(source, module, str(file))
        except (SyntaxError, UnicodeDecodeError):
            continue
        package.modules[module] = str(file)
        for function in functions:
            package.functions[function.key] = function  # a later definition replaces an earlier one, as in Python
    return package
