import ast
from textwrap import dedent

import pytest

from howwrong.faults import _slip, _swap_digits, candidates, choose, find_function, plant


def faults_of(body, name="f"):
    code = dedent(body)
    return code, candidates(code, f"m:{name}")


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("a + b", {"a - b", "a"}),
        ("a - b", {"a + b", "a"}),
        ("a * b", {"a / b", "a"}),
        ("a * 3.6", {"a", "a / 3.6", "6.3"}),
        ("1000 * a", {"a", "1000 / a", "100"}),
        ("a ** 3", {"a ** 4"}),
        ("-a", {"a"}),
        ("a < b", {"a >= b"}),
        ("a >= b", {"a < b"}),
        ("np.sum(a)", {"np.mean(a)"}),
        ("a.std()", {"a.var()"}),
        ("np.sin(a)", {"np.cos(a)"}),
        ("np.radians(a)", {"a"}),
        ("np.log(a)", {"np.log10(a)"}),
        ("np.std(a, ddof=1)", {"np.var(a, ddof=1)", "np.std(a, ddof=0)"}),
        ("g(a, b)", {"g(b, a)"}),
        ("a * 17.27", {"a / 17.27", "a", "17.72"}),
        ("a + 237.3", {"a - 237.3", "a", "233.7"}),
    ],
)
def test_each_kind_of_mistake(expression, expected):
    _, found = faults_of(f"def f(a, b):\n    return {expression}\n")
    assert {f.after for f in found} == expected


def test_error_handling_and_plumbing_are_left_alone():
    _, found = faults_of('''
        def f(a, n=33):
            """Adds 45 to a."""
            if a < 0:
                raise ValueError(f"{a + 45} is too small")
            assert a > 5
            name = "f" + a + "x" * 40
            box = np.zeros((44, 3))
            return a
    ''')
    assert found == []


@pytest.mark.parametrize(("right", "wrong"), [(17.27, 17.72), (243.12, 241.32), (0.0065, 0.0056), (45, 54), (110, 101)])
def test_a_typing_mistake_swaps_two_digits(right, wrong):
    assert _swap_digits(right) == wrong


@pytest.mark.parametrize(("right", "wrong"), [(55, 56), (7, 8), (1000, 100), (10, 1), (0.5, 5.0)])
def test_other_numbers_get_the_slip_that_people_make(right, wrong):
    assert _slip(right) == wrong


@pytest.mark.parametrize("value", [55, 7, 10, 1e-07])
def test_no_swap_when_it_would_change_nothing_or_drop_a_digit(value):
    assert _swap_digits(value) is None


def test_planting_changes_only_the_chosen_place():
    code, found = faults_of('''
        def other(a):
            return a + 25.4

        def f(a):
            b = a + 25.4
            return b * 2.54
    ''')
    fault = next(f for f in found if f.before == "a + 25.4" and f.action == "flip_operator")
    tree = plant(ast.parse(code), fault)
    assert ast.unparse(find_function(tree, "f")) == "def f(a):\n    b = a - 25.4\n    return b * 2.54"
    assert ast.unparse(find_function(tree, "other")) == "def other(a):\n    return a + 25.4"


def test_every_planted_mistake_is_valid_python_and_marked_once():
    code, found = faults_of('''
        def f(a, b, scale=3.5):
            total = 0.0
            for x in a:
                total += max(x, b) * 1.8 - x ** 2
            match b:
                case 30:
                    total = total / 1000
                case _:
                    total = -total
            return (np.mean(a) if total > 45 else np.sqrt(total)) + scale
    ''')
    assert len(found) >= 12
    for fault in found:
        text = ast.unparse(plant(ast.parse(code), fault, marker="__mark__"))
        compile(text, "f", "exec")
        assert text.count("__mark__") == 1


def test_the_order_is_repeatable_and_starts_with_different_kinds():
    _, found = faults_of("def f(a, b):\n    return np.sin(a) * 45.6 + b ** 3 - np.sum(b) / 1000\n")
    first = choose(found, seed=1)
    assert first == choose(list(found), seed=1)
    assert sorted(first, key=str) == sorted(found, key=str)
    kinds = {f.kind for f in found}
    assert {f.kind for f in first[: len(kinds)]} == kinds


def test_methods_are_found_by_their_full_name():
    code, found = faults_of("class A:\n    def f(self, a):\n        return a + 25.4\n", name="A.f")
    assert "a - 25.4" in ast.unparse(plant(ast.parse(code), next(f for f in found if f.action == "flip_operator")))
