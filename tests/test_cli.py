"""Small readers of the command line. The self-check found that no test looked at their numbers."""
import argparse
from types import SimpleNamespace

import pytest

from howwrong import cli
from howwrong.cli import _seconds, _share
from howwrong.source import locate, scan


@pytest.mark.parametrize(("text", "expected"), [("90s", 90), ("90", 90), ("1.5 m", 90), (" 2h ", 7200), ("0s", 0)])
def test_times(text, expected):
    assert _seconds(text) == expected


@pytest.mark.parametrize(("text", "expected"), [("10%", 0.1), ("0.1 %", 0.001), ("150%", 1.5)])
def test_shares(text, expected):
    assert _share(text) == pytest.approx(expected, rel=1e-12)


@pytest.mark.parametrize(("read", "text"), [(_seconds, "soon"), (_seconds, "-5s"), (_share, "10"), (_share, "ten%")])
def test_anything_else_is_refused(read, text):
    with pytest.raises(argparse.ArgumentTypeError, match="is not a"):
        read(text)


def test_the_formulas_of_a_package_are_read_once_for_all_test_files(tmp_path, monkeypatch):
    """Reading them again for every test file took 80 seconds on a package with 1,000 functions, after the time limit."""
    (tmp_path / "heat.py").write_text("def index(t, h):\n    return 1.8 * t + 0.55 * h - 26\n")
    tests = {}
    for number in range(5):
        file = tmp_path / f"test_{number}.py"
        file.write_text(f"from heat import index\n\n\ndef test_{number}():\n    assert index({number}, 2) == 1.8 * {number} + 0.55 * 2 - 26\n")
        tests[f"{file.name}::test_{number}"] = {"outcome": "passed", "file": str(file)}
    package = scan(locate(str(tmp_path / "heat.py")))
    check = SimpleNamespace(package=package, wanted=None, functions={"heat:index": SimpleNamespace(tests=list(tests))}, tests=tests)
    read, calls = cli.code_formulas, []
    monkeypatch.setattr(cli, "code_formulas", lambda *given: calls.append(given) or read(*given))
    assert {test: list(functions) for test, functions in cli._repeats(check).items()} == {test: ["heat:index"] for test in tests}
    assert len(calls) == 1


def test_a_method_that_only_stores_its_result_is_compared_with_the_tests_of_its_class(tmp_path):
    """Found in statsmodels: the test repeated a wrong formula of a private method that returns nothing."""
    (tmp_path / "season.py").write_text(
        "import numpy as np\n\n\nclass Model:\n    def __init__(self, r, n):\n        self.r, self.n = r, n\n        self._decide()\n\n"
        "    def _decide(self):\n        stat = self.n * self.r[-1] ** 2 / np.sum(self.r[:-1] ** 2)\n        self.seasonal = stat > 2.7\n"
    )
    file = tmp_path / "test_season.py"
    file.write_text(
        "import numpy as np\nfrom season import Model\n\nR = np.array([1.0, 0.5, 0.4])\n\n\n"
        "def test_copied():\n    stat = 90 * R[-1] ** 2 / np.sum(R[:-1] ** 2)\n    assert Model(R, 90).seasonal is bool(stat > 2.7)\n\n\n"
        "def test_from_a_paper():\n    assert Model(R, 90).seasonal\n\n\n"
        "def test_with_a_short_formula():\n    assert Model(R, 90).seasonal is bool(np.sum(R ** 2) > 1)\n\n\n"
        "def test_of_something_else():\n    assert 90 * R[-1] ** 2 / np.sum(R[:-1] ** 2) > 2.7\n"
    )
    names = ["test_copied", "test_from_a_paper", "test_with_a_short_formula", "test_of_something_else"]
    tests = {f"test_season.py::{name}": {"outcome": "passed", "file": str(file)} for name in names}
    check = SimpleNamespace(package=scan(locate(str(tmp_path / "season.py"))), wanted=None, functions={}, tests=tests)
    found = {test: list(functions) for test, functions in cli._repeats(check).items()}
    assert found == {"test_season.py::test_copied": ["season:Model._decide"]}
