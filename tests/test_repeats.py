import ast
from textwrap import dedent

import pytest

from howwrong.repeats import code_formulas, formulas, mentioned_functions, named_numbers, repeated_formulas

CODE = '''
def vapour_pressure(t, rh):
    es = 6.112 * np.exp(17.67 * t / (t + 243.5))
    return rh / 100 * es
'''


def repeats(tests):
    return repeated_formulas(dedent(tests), code_formulas({"vapour_pressure": ast.parse(CODE).body[0]}))


def test_the_same_formula_with_other_names_and_another_order():
    found = repeats('''
        def test_value():
            temp = 20.0
            saturation = math.exp(temp * 17.67 / (243.5 + temp)) * 6.112
            assert vapour_pressure(temp, 50) == pytest.approx(0.5 * saturation)
    ''')
    assert list(found) == ["test_value"]


def test_a_formula_in_a_helper_or_a_constant():
    found = repeats('''
        LIMIT = 6.112 * np.exp(17.67 * 20 / (20 + 243.5))

        def expected(t):
            return 6.112 * np.exp(17.67 * t / (t + 243.5))

        def test_helper():
            assert vapour_pressure(20, 100) == approx(expected(20))

        def test_constant():
            assert vapour_pressure(20, 100) < LIMIT
    ''')
    assert set(found) == {"test_helper", "test_constant"}


def test_an_expected_value_from_outside_is_not_flagged():
    assert repeats('''
        def test_table_value():
            assert vapour_pressure(20.0, 100.0) == approx(23.37, abs=0.05)

        def test_doubles_with_humidity():
            assert vapour_pressure(20.0, 80.0) == approx(2 * vapour_pressure(20.0, 40.0))
    ''') == {}


def test_another_constant_is_another_formula():
    assert repeats('''
        def test_other_source():
            assert vapour_pressure(20, 100) == approx(6.1078 * np.exp(17.27 * 20 / (20 + 237.3)))
    ''') == {}


@pytest.mark.parametrize(
    ("in_the_code", "in_the_test", "same"),
    [
        ("a * 2.5 - b / 3.5", "x * 2.5 - y / 3.5", True),
        ("a * 2.5 - b / 3.5", "-y / 3.5 + 2.5 * x", True),
        ("a * 2.5 - b / 3.5", "x * 2.5 + y / 3.5", False),
        ("a * 2.5 - b / 3.5", "x / 3.5 - y * 2.5", False),
        ("a * 2.5 - b / 3.5", "x * 2.5 - y / 3.6", False),
        ("a * 2.5 - b / 3.5", "x * 2.5 - y / 3.5 - z", True),  # the whole formula, inside a longer one
        ("a * 2.5 - b / 3.5", "-(y / 3.5 - x * 2.5)", True),
        ("a * 2.5 - b / 3.5", "-(y / 3.5 + x * 2.5)", False),
        ("2.5 * exp(a * b)", "2.5 * exp(x * y * z)", False),
        ("2.5 * exp(a * b)", "np.exp(y * x) * 2.5", True),
        ("np.sum((a - b) ** 2) / np.sum(a ** 2)", "((o - s) ** 2).sum() / (o ** 2).sum()", True),
        ("np.sum((a - b) ** 2) / np.sum(a ** 2)", "((o - s) ** 2).sum() / (o ** 2).mean()", False),
        ("sqrt(a ** 2 + b ** 2)", "math.sqrt(y ** 2 + x ** 2)", True),
    ],
)
def test_which_expressions_are_the_same_formula(in_the_code, in_the_test, same):
    code = ast.parse(f"def f(a, b):\n    return {in_the_code}\n").body[0]
    whole = max(formulas(code), key=len)
    found = repeated_formulas(f"def test_f():\n    assert f(1, 2) == {in_the_test}\n", code_formulas({"f": code}))
    assert (whole in found.get("test_f", {}).get("f", [])) is same


NAMED = """
SLOPE: float = 0.31
INTERCEPT = 17.8
OFFSET = -2.5

def comfort(t):
    return SLOPE * t + INTERCEPT

def hidden(t, SLOPE):
    INTERCEPT = t / 4
    return SLOPE * t + INTERCEPT

def lower(t):
    return OFFSET + SLOPE * t
"""


@pytest.mark.parametrize(
    ("function", "expected", "same"),
    [
        ("comfort", "0.31 * 13 + 17.8", True),
        ("comfort", "0.31 * 13 + 17.8 + 3.5", True),
        ("comfort", "A * 13 + B", True),
        ("comfort", "25 * 1.8 + 32", False),  # a conversion to Fahrenheit has the same shape
        ("comfort", "0.33 * 13 + 18.8", False),
        ("hidden", "0.31 * 13 + 17.8", False),
        ("lower", "0.31 * 13 - 2.5", True),
        ("lower", "0.31 * 13 + 2.5", False),
    ],
)
def test_numbers_that_have_a_name_in_the_file(function, expected, same):
    tree = ast.parse(NAMED)
    code = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    tests = f"A = 0.31\nB = 17.8\n\ndef test_f():\n    assert {function}(13) == {expected}\n"
    found = repeated_formulas(tests, code_formulas({function: code[function]}, {function: named_numbers(tree)}))
    assert bool(found) is same


@pytest.mark.parametrize(("in_the_code", "in_the_test", "same"), [
    ("a * b + c", "20 * 1.8 + 32", False),  # too common to say anything
    ("a * b + c / d", "2 * 3 + 4 / 5", True),
    ("sqrt(a * b)", "math.sqrt(2 * 8)", True),
])
def test_a_shape_without_numbers_needs_three_operations(in_the_code, in_the_test, same):
    code = ast.parse(f"def f(a, b, c, d):\n    return {in_the_code}\n").body[0]
    assert bool(repeated_formulas(f"def test_f():\n    assert f(1, 2, 3, 4) == {in_the_test}\n", code_formulas({"f": code}))) is same


def test_a_variable_that_changes_is_not_replaced_by_its_first_value():
    once = ast.parse("def f(a):\n    k = a * 2.5\n    return sqrt(k + 3.5)\n").body[0]
    twice = ast.parse("def f(a):\n    k = a * 2.5\n    k += 1\n    return sqrt(k + 3.5)\n").body[0]
    again = ast.parse("def f(a):\n    k = a * 2.5\n    k = k / 4.5\n    return sqrt(k + 3.5)\n").body[0]
    whole = "sqrt(sum(+3.5,+mul(2.5,v)))"
    assert whole in formulas(once)
    assert whole not in formulas(twice)
    assert whole not in formulas(again)


def test_which_functions_a_test_is_about():
    tests = dedent('''
        CASES = [1, 2]

        def check(x):
            assert first(x) > 0

        class TestAll:
            def test_a(self):
                check(1)

            def test_b(self):
                assert pkg.second(2) == 3
    ''')
    assert mentioned_functions(tests, {"first", "second", "third"}) == {"test_a": {"first"}, "test_b": {"second"}}


def test_units_in_decorators_and_type_hints_are_not_a_formula():
    code = ast.parse(dedent('''
        @validate(density={"unit": u.m**-3})
        def debye(density: u.Quantity[u.m**-3], temperature) -> u.Quantity[u.m**-3]:
            return sqrt(8.854e-12 * temperature / density)
    ''')).body[0]
    known = code_formulas({"debye": code})
    assert not repeated_formulas("def test_units():\n    assert debye(5e19 * u.m**-3, 3).unit == u.m\n", known)
    assert repeated_formulas("def test_copy():\n    assert debye(5e19, 3) == sqrt(8.854e-12 * 3 / 5e19)\n", known)


def test_a_negative_power_of_one_unit_is_one_operation():
    known = code_formulas({"f": ast.parse("def f(n):\n    return n / u.m**-3\n").body[0]})
    assert "pow(v,neg(3))" not in known.get("f", ({}, {}))[0]
