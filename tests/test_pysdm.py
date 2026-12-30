"""The version for PySDM in the folder pysdm. The workflow pysdm.yml runs it on PySDM itself."""

import importlib.util
import json
import pathlib
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("pysdm_check", ROOT / "pysdm" / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

BEFORE = '''
class Kirchhoff:
    """latent heat"""

    def __init__(self, _):
        pass

    @staticmethod
    def lv(const, T):
        """old words"""
        return const.l_tri + (const.c_pv - const.c_pw) * (T - const.T_tri)

    @staticmethod
    def ls(const, T):
        return const.l_tri
'''
PATH = "PySDM/physics/latent_heat/kirchhoff.py"
LV, LS = "PySDM.physics.latent_heat.kirchhoff:Kirchhoff.lv", "PySDM.physics.latent_heat.kirchhoff:Kirchhoff.ls"


def test_only_static_methods_are_formulas():
    assert set(check.formulas(BEFORE, PATH)) == {LV, LS}


def test_other_words_and_line_breaks_are_not_a_change():
    after = BEFORE.replace("old words", "new words").replace("+ (const.c_pv", "+ (\n            const.c_pv")
    assert after != BEFORE
    assert check.formulas(after, PATH) == check.formulas(BEFORE, PATH)


@pytest.fixture
def repository(tmp_path, monkeypatch):
    def git(*args):
        subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@example.org", *args], cwd=tmp_path, check=True, capture_output=True)

    def commit(files):
        for name, text in files.items():
            (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / name).write_text(text, encoding="utf-8")
        git("add", "-A")
        git("commit", "-q", "-m", "change")

    git("init", "-q", "-b", "main")
    commit({PATH: BEFORE, "PySDM/other.py": "x = 1\n"})
    git("checkout", "-q", "-b", "change")
    monkeypatch.chdir(tmp_path)
    return commit


def test_a_changed_and_a_new_formula_are_found(repository):
    new = "class Constant:\n    @staticmethod\n    def lv(const, T):\n        return const.l_tri\n"
    repository({PATH: BEFORE.replace("(T - const.T_tri)", "(const.T_tri - T)"), "PySDM/physics/latent_heat/constant.py": new})
    assert sorted(check.changed_formulas("main")) == ["PySDM.physics.latent_heat.constant:Constant.lv", LV]


def test_a_change_elsewhere_is_not_a_changed_formula(repository):
    repository({"PySDM/other.py": "x = 2\n", PATH: BEFORE.replace("old words", "new words")})
    assert check.changed_formulas("main") == []


def test_what_others_changed_on_main_does_not_count(repository, tmp_path):
    repository({PATH: BEFORE.replace("return const.l_tri\n", "return 2 * const.l_tri\n")})
    run = lambda *args: subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@example.org", *args], cwd=tmp_path, check=True, capture_output=True)
    run("checkout", "-q", "main")
    (tmp_path / PATH).write_text(BEFORE.replace("(T - const.T_tri)", "T"), encoding="utf-8")
    run("commit", "-qam", "main moves on")
    run("checkout", "-q", "change")
    assert check.changed_formulas("main") == [LS]


def test_groups_hold_every_test_once_and_take_about_the_same_time():
    seconds = {"slow": 60, "a": 20, "b": 20, "c": 20, "d": 1}
    parts = check.groups(list(seconds), seconds, 2)
    assert sorted(t for _, tests in parts for t in tests) == sorted(seconds)
    assert max(d for d, _ in parts) < 65


def test_the_page_says_what_passes_and_what_a_test_notices():
    row = {"formula": LV, "tests": 80, "passes": "10%", "noticed": "100%", "by": "test_a[1]", "note": ""}
    text = check.page([row], 290)
    assert "| `latent_heat.kirchhoff:Kirchhoff.lv` | 80 | **10% too high** | 100% too high (`test_a[1]`) |" in text
    assert "**twice the right value**" in check.page([{**row, "passes": "100%", "noticed": None, "by": None}], 1)
    assert "nothing from 0.1% up" in check.page([{**row, "passes": None, "noticed": "0.1%"}], 1)
    assert "no unit test calls it" in check.page([{**row, "passes": None, "noticed": None, "by": None, "note": "no unit test calls it"}], 1)
    assert "touches no formula" in check.page([], 0)


SMALL_PYSDM = {
    "PySDM/__init__.py": "",
    "PySDM/physics/__init__.py": "",
    "PySDM/physics/kirchhoff.py": """
class Kirchhoff:
    @staticmethod
    def lv(const, T):
        return const.l_tri - 2400 * (T - 273)

    @staticmethod
    def unused(const, T):
        return const.l_tri * T

    @staticmethod
    def frozen(T):
        return T < 273
""",
    "PySDM/formulae.py": """
from functools import partial
from types import SimpleNamespace
from PySDM.physics.kirchhoff import Kirchhoff


def _formula(func, constants, dimensional_analysis):
    return partial(func, constants)


class Formulae:
    def __init__(self):
        self.lv = _formula(Kirchhoff.lv, constants=SimpleNamespace(l_tri=2.5e6), dimensional_analysis=False)
""",
    "PySDM/physics/dimensional_analysis.py": """
from importlib import reload
from PySDM import formulae


class DimensionalAnalysis:
    def __enter__(self):
        reload(formulae)

    def __exit__(self, *_):
        reload(formulae)
""",
    "tests/unit_tests/test_lv.py": """
from types import SimpleNamespace
from PySDM import formulae
from PySDM.physics.dimensional_analysis import DimensionalAnalysis
from PySDM.physics.kirchhoff import Kirchhoff


def test_value():
    assert abs(formulae.Formulae().lv(273) - 2.5e6) < 1e5


def test_direct_call():
    assert Kirchhoff.lv(SimpleNamespace(l_tri=2.5e6), 273) < 5.5e6  # would fail if the factor were used twice


def test_true_or_false():
    assert Kirchhoff.frozen(272) is True


def test_after_a_reload():
    with DimensionalAnalysis():
        assert formulae.Formulae().lv(273) < 5.5e6


def test_something_else():
    assert True


def test_broken():
    assert formulae.Formulae().lv(273) < 0
""",
}


def test_the_whole_check_on_a_small_package(tmp_path):
    for name, text in SMALL_PYSDM.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(text, encoding="utf-8")
    names = ["PySDM.physics.kirchhoff:Kirchhoff.lv", "PySDM.physics.kirchhoff:Kirchhoff.unused", "PySDM.physics.kirchhoff:Kirchhoff.frozen"]
    command = [sys.executable, str(ROOT / "pysdm" / "check.py"), "--only", *names, "--jobs", "2", "--json", "rows.json", "--summary", "page.md"]
    subprocess.run(command, cwd=tmp_path, check=True, capture_output=True, timeout=100)
    lv, unused, frozen = json.loads((tmp_path / "rows.json").read_text(encoding="utf-8"))
    assert (lv["tests"], lv["noticed"], lv["by"], lv["passes"]) == (3, "10%", "test_value", "1%")
    assert (unused["tests"], unused["note"]) == (0, "no unit test calls it")
    assert (frozen["tests"], frozen["note"]) == (1, "its result is 0, true or false, or not a number in these tests")
    assert "**1% too high** | 10% too high (`test_value`)" in (tmp_path / "page.md").read_text(encoding="utf-8")


def test_the_example_on_github_runs_the_same_steps():
    def steps(path):
        return [line.strip("- ") for line in (ROOT / path).read_text(encoding="utf-8").splitlines() if "uses: " in line or "run: " in line]

    assert steps("pysdm/howwrong.yml") == steps(".github/workflows/pysdm.yml")
    assert len(steps("pysdm/howwrong.yml")) == 4
