import json

import pytest

from howwrong.cli import main

PROJECT = {
    "heat/__init__.py": "",
    "heat/core.py": '''
        def to_kelvin(t_c: float) -> float:
            """Celsius to kelvin.

            Adds 273.15.
            """
            secret = 273.51
            return t_c + secret

        def ratio(a, b=2):
            return a / b

        class Sensor:
            """Reads millivolts."""

            def read(self, mv: float) -> float:
                """Degrees, 25 mV each."""
                return mv / 25
    ''',
    "from_docs/test_core.py": '''
        import pytest
        from heat.core import Sensor, to_kelvin

        @pytest.mark.parametrize(("c", "k"), [(0.0, 273.15), (100.0, 373.15), (-273.15, 0.0)])
        def test_kelvin(c, k):
            assert to_kelvin(c) == pytest.approx(k)

        def test_difference_is_kept():
            assert to_kelvin(30.0) - to_kelvin(20.0) == pytest.approx(10.0)

        def test_sensor():
            assert Sensor().read(50.0) == 2.0
    ''',
}


def test_the_brief_shows_the_promise_and_hides_the_code(project, capsys):
    project(PROJECT)
    main(["brief", "heat.core.to_kelvin"])
    text = capsys.readouterr().out
    assert "def to_kelvin(t_c: float) -> float: ..." in text and "Adds 273.15." in text
    assert "secret" not in text and "273.51" not in text


def test_the_brief_of_a_method_includes_the_class(project, capsys):
    project(PROJECT)
    main(["brief", "Sensor.read", "--package", "heat"])
    text = capsys.readouterr().out
    assert "Reads millivolts." in text and "25 mV each" in text and "mv / 25" not in text


def test_a_function_without_description_asks_for_one(project, capsys):
    project(PROJECT)
    main(["brief", "heat.core.ratio"])
    assert "There is no description." in capsys.readouterr().out


def test_an_unclear_name_is_refused(project):
    project(PROJECT)
    with pytest.raises(SystemExit, match="no such function"):
        main(["brief", "heat.core.nothing"])


def test_compare_flags_the_function_that_breaks_its_promise(project, capsys):
    project(PROJECT)
    main(["compare", "heat", "--tests", "from_docs", "--json", "out.json"])
    text = capsys.readouterr().out
    rows = {r["function"]: r for r in json.load(open("out.json"))}
    wrong = rows["heat.core:to_kelvin"]
    assert (wrong["agree"], wrong["disagree"], wrong["share"], wrong["look_at_the_code"]) == (1, 3, 0.75, True)
    right = rows["heat.core:Sensor.read"]
    assert (right["agree"], right["disagree"], right["look_at_the_code"]) == (1, 0, False)
    assert "**1 of 2 functions need a person to compare the code with its source.**" in text
    assert "273.15" in text


def test_the_threshold_can_be_changed(project, capsys):
    project(PROJECT)
    for threshold, expected in (("74%", 1), ("76%", 0)):  # three of four tests disagree with one function
        main(["compare", "heat", "--tests", "from_docs", "--ask-at", threshold, "--json", "out.json"])
        assert sum(r["look_at_the_code"] for r in json.load(open("out.json"))) == expected
