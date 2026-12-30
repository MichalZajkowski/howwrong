from textwrap import dedent

import pytest

from howwrong.source import functions_in, locate, scan

CODE = dedent('''
    from typing import overload

    @overload
    def f(x: int) -> int: ...
    @overload
    def f(x: str) -> str: ...
    def f(x):
        """Doubles."""
        return x * 2

    try:
        import fast
    except ImportError:
        def fallback(x):
            return x

    class Tank:
        @property
        def level(self):
            return self._level
        @level.setter
        def level(self, value):
            self._level = value
        def drain(self):
            def helper():
                return 1
            helper()

    @numba.njit
    def quick(x):
        return x

    def numbers():
        yield 1
''')


def by_name(code):
    return {f.qualname: f for f in functions_in(code, "pkg.mod", "mod.py")}


def test_finds_functions_methods_and_fallbacks():
    assert set(by_name(CODE)) == {"f", "fallback", "Tank.level", "Tank.drain", "quick", "numbers"}


def test_the_working_definition_wins_over_overloads_and_setters():
    found = by_name(CODE)
    assert found["f"].has_doc and found["f"].returns == 1
    assert found["Tank.level"].returns == 1


def test_a_return_inside_a_nested_function_does_not_count():
    assert by_name(CODE)["Tank.drain"].returns == 0


def test_compiled_functions_and_generators_are_marked():
    found = by_name(CODE)
    assert [n for n, f in found.items() if f.compiled] == ["quick"]
    assert [n for n, f in found.items() if f.is_generator] == ["numbers"]


@pytest.mark.parametrize(
    ("code", "compiled"),
    [
        ("@njit\ndef f(x): return x", True),
        ("@numba.jit(nopython=True)\ndef f(x): return x", True),
        ("@cast(Callable, vectorize([float64(float64)], cache=True))\ndef f(x): return x", True),
        ("@partial(jax.jit, static_argnums=0)\ndef f(x): return x", True),
        ("@cast(Callable, np.vectorize)\ndef f(x): return x", False),
        ("@vectorize([float64(float64)])\ndef f(x): return x", True),
        ("@jax.jit\ndef f(x): return x", True),
        ("def f(x): return x\nfast = njit(f)", True),
        ("def f(x): return x\nfast = jit(nopython=True)(f)", True),
        ("@np.vectorize\ndef f(x): return x", False),
        ("@lru_cache(maxsize=9)\ndef f(x): return x", False),
        ("def f(x): return x\ng = run(f)", False),
    ],
)
def test_compiled_code_is_recognised(code, compiled):
    assert by_name(code)["f"].compiled is compiled


def test_scan_by_path_and_by_name_give_the_same_functions(project, monkeypatch):
    root = project({
        "src/tank/__init__.py": "",
        "src/tank/flow.py": "def rate(v):\n    return v / 2\n",
        "src/tank/tests/test_flow.py": "def test_rate():\n    return 1\n",
    })
    by_path = scan(locate("src/tank"))
    monkeypatch.syspath_prepend(str(root / "src"))
    by_import = scan(locate("tank"))
    assert list(by_path.functions) == list(by_import.functions) == ["tank.flow:rate"]
    assert by_path.root == by_import.root == (root / "src").resolve()


def test_unknown_package_gives_a_readable_message():
    with pytest.raises(SystemExit, match="cannot find the package 'no_such_package_here'"):
        locate("no_such_package_here")
