import ast
from textwrap import dedent

from howwrong.repeats import mentioned_functions, repeated_formulas

CODE = '''
def vapour_pressure(t, rh):
    es = 6.112 * np.exp(17.67 * t / (t + 243.5))
    return rh / 100 * es
'''


def repeats(tests):
    return repeated_formulas(dedent(tests), {"vapour_pressure": ast.parse(CODE).body[0]})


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
