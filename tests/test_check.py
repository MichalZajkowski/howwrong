"""The whole tool on small projects whose weak spots are known in advance."""
import json
import subprocess
import textwrap
from types import SimpleNamespace

import pytest

from howwrong import report, runner
from howwrong.cli import _find_keys, main
from howwrong.source import locate, scan

SPEED = {
    "speed/__init__.py": "",
    "speed/core.py": '''
        def to_kmh(v):
            """Metres per second to kilometres per hour."""
            return v * 3.6

        def energy(m, v):
            return 0.5 * m * v ** 2

        def drag(v):
            return 0.61 * v ** 2

        def unused(v):
            return v / 7.5

        def count(v):
            return 5

        def rarely(v):
            if v > 1000:
                return v * 4.32
            return 1.25
    ''',
    "tests/test_core.py": '''
        import pytest
        from speed.core import count, drag, energy, rarely, to_kmh

        def test_exact():
            assert to_kmh(10.0) == 36.0

        def test_five_percent():
            assert energy(2.0, 3.0) == pytest.approx(9.0, rel=0.05)

        def test_only_positive():
            assert drag(3.0) > 0

        def test_count():
            assert count(1) == 5

        def test_rarely():
            assert rarely(1.0) == 1.25
    ''',
}


def run(capsys, *arguments):
    code = main(["check", *arguments, "--jobs", "2", "--json", "out.json"])
    text = capsys.readouterr().out
    with open("out.json", encoding="utf-8") as file:
        return code, text, json.load(file)


def noticed(data):
    return {k.split(":")[1]: (f["smallest_error_noticed"], f["largest_error_missed"]) for k, f in data["functions"].items() if f["numerical"]}


def test_it_measures_the_smallest_error_each_test_notices(project, capsys):
    project(SPEED)
    code, text, data = run(capsys, "speed", "--mistakes", "2")
    assert code == 0
    assert noticed(data) == {"to_kmh": (0.001, None), "energy": (0.1, 0.01), "drag": (None, 1.0), "rarely": (0.001, None)}
    assert data["no_test_runs"] == ["speed.core:unused"]
    assert not data["functions"]["speed.core:count"]["numerical"]
    assert "**1 of 4 checked functions could return a result that is 10% wrong, and every test would still pass.**" in text
    assert "| `core.drag` | 100% (twice the right value) | 1 |" in text
    planted = {k.split(":")[1]: [f["outcome"] for f in info["planted"]] for k, info in data["functions"].items()}
    assert planted["to_kmh"] == ["noticed", "noticed"]
    assert planted["drag"] == ["missed", "missed"]
    assert set(planted["rarely"]) <= {"not run", "no effect", "noticed", "crashed"}


def test_files_on_disk_are_not_touched(project, capsys):
    root = project(SPEED)
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    run(capsys, "speed", "--mistakes", "1", "--only", "drag")
    after = {p: p.read_bytes() for p in root.rglob("*") if p.is_file() and p.name != "out.json"}
    assert after == before


def test_a_shared_fixture_and_a_module_value_count_for_every_test_that_uses_them(project, capsys):
    project({
        "lab/__init__.py": "",
        "lab/core.py": "def mean(x):\n    return sum(x) / len(x)\n\ndef slope(x):\n    return x * 2.5\n",
        "tests/test_lab.py": '''
            import pytest
            from lab.core import mean, slope

            SLOPE = slope(2.0)

            @pytest.fixture(scope="module")
            def value():
                return mean([1.0, 2.0, 6.0])

            def test_first_looks_only_at_the_sign(value):
                assert value > 0

            def test_second_checks_the_value(value):
                assert value == 3.0

            def test_slope():
                assert SLOPE == 5.0
        ''',
    })
    _, _, data = run(capsys, "lab", "--mistakes", "0")
    assert noticed(data) == {"mean": (0.001, None), "slope": (0.001, None)}
    assert data["functions"]["lab.core:mean"]["first_test_to_notice"].endswith("test_second_checks_the_value")


def test_failing_random_and_overlooked_tests_are_named(project, capsys):
    project({
        "mix/__init__.py": "def f(x):\n    return x * 1.5\n",
        "tests/test_mix.py": '''
            import os
            from mix import f

            def test_already_broken():
                assert f(2.0) == 4.0

            def test_good():
                assert f(2.0) == 3.0

            def test_flaky():
                here = os.environ["HOWWRONG_PLAN"]
                assert here.endswith("plan1.json")
        ''',
        "tests/testmore.py": "def test_more():\n    assert True\n",
        "tests/test_unloadable.py": "import module_that_is_missing\n\ndef test_never():\n    assert True\n",
    })
    _, text, data = run(capsys, "mix", "--mistakes", "0")
    assert data["tests_failing_before_any_change"] == ["tests/test_mix.py::test_already_broken"]
    assert data["tests_not_repeatable"] == ["tests/test_mix.py::test_flaky"]
    assert data["test_files_not_run"] == ["tests/testmore.py"]
    assert data["test_files_not_loaded"] == ["tests/test_unloadable.py"]
    assert noticed(data) == {"f": (0.001, None)}
    assert "`tests/testmore.py`" in text


def test_the_time_limit_is_kept_and_what_was_left_out_is_listed(project, capsys):
    project(SPEED)
    _, text, data = run(capsys, "speed", "--budget", "0s")
    assert data["functions_measured"] == 0
    assert set(data["out_of_time"]) == {f"speed.core:{n}" for n in ("to_kmh", "energy", "drag", "count", "rarely")}
    assert "The time limit was reached before 5 functions" in text


def test_only_changed_functions(project, capsys):
    root = project(SPEED)
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false"]
    for command in (["init", "-q"], ["add", "."], ["commit", "-qm", "start"]):
        subprocess.run([*git, *command], check=True, cwd=root)
    _, text = main(["check", "speed", "--changed-since", "HEAD"]), capsys.readouterr().out
    assert "No function of `speed` changed since `HEAD`." in text
    core = root / "speed/core.py"
    core.write_text(core.read_text().replace("0.61", "0.62"))
    _, _, data = run(capsys, "speed", "--changed-since", "HEAD", "--mistakes", "0")
    assert list(data["functions"]) == ["speed.core:drag"]


def test_only_takes_functions_modules_and_subpackages(project):
    project({
        "wide/__init__.py": "def top(x):\n    return x\n",
        "wide/heat.py": "def index(x):\n    return x\n",
        "wide/heat_old.py": "def old(x):\n    return x\n",
        "wide/sun/__init__.py": "",
        "wide/sun/angle.py": "class Path:\n    def zenith(self):\n        return 1.0\n",
        "wide/sun/time.py": "def noon(x):\n    return x\n",
    })
    package = scan(locate("wide"))
    assert _find_keys(package, "wide.heat") == ["wide.heat:index"]
    assert _find_keys(package, "wide.sun") == ["wide.sun.angle:Path.zenith", "wide.sun.time:noon"]
    assert _find_keys(package, "zenith") == ["wide.sun.angle:Path.zenith"]
    assert _find_keys(package, "wide.sun.angle:Path.zenith") == ["wide.sun.angle:Path.zenith"]
    with pytest.raises(SystemExit, match="no such function"):
        _find_keys(package, "sun")


@pytest.mark.parametrize(("function", "size", "expected"), [("drag", "10%", 1), ("energy", "10%", 0), ("energy", "1%", 1), ("to_kmh", "0.1%", 0)])
def test_the_exit_code_can_guard_a_pull_request(project, capsys, function, size, expected):
    project(SPEED)
    code, _, _ = run(capsys, "speed", "--only", function, "--mistakes", "0", "--fail-over", size)
    assert code == expected


def test_a_project_whose_tests_cannot_run_gives_the_reason(project, capsys):
    project({"bad/__init__.py": "def f():\n    return 1.5\n", "tests/test_bad.py": "import module_that_is_missing\n"})
    with pytest.raises(SystemExit, match="module_that_is_missing"):
        main(["check", "bad"])


def test_a_mistake_that_never_ends_is_stopped(project, capsys, monkeypatch):
    from howwrong import report, runner

    project({
        "loop/__init__.py": textwrap.dedent('''
            def halve(x):
                while x > 1.5:
                    x = x - 0.75
                return x
        '''),
        "tests/test_loop.py": "from loop import halve\n\ndef test_halve():\n    assert halve(3.0) == 1.5\n",
    })
    monkeypatch.setattr(runner.Check, "_timeout", lambda self, result: 4.0)
    _, _, data = run(capsys, "loop", "--mistakes", "3")
    outcomes = {f["after"]: f["error"] for f in data["functions"]["loop:halve"]["planted"] if f["outcome"] == "crashed"}
    assert outcomes.get("x + 0.75") == "timeout" or outcomes.get("x") == "timeout"


def test_functions_that_numba_compiles_are_listed_not_checked(project, capsys):
    pytest.importorskip("numba")
    project({
        "fast/__init__.py": '''
            from numba import njit

            def outer(x):
                return inner(x) + 1.5

            def inner(x):
                return x * 2.5

            compiled = [njit(f) for f in (inner,)][0]
        ''',
        "tests/test_fast.py": '''
            from fast import compiled, outer

            def test_outer():
                assert outer(2.0) == 6.5

            def test_compiled():
                assert compiled(2.0) == 5.0
        ''',
    })
    _, text, data = run(capsys, "fast", "--mistakes", "0")
    assert noticed(data) == {"outer": (0.001, None)}
    assert data["compiled_not_checked"] == ["fast:inner"]
    assert data["tests_failing_before_any_change"] == []


def test_a_file_that_numba_refuses_twice_is_left_out_as_a_whole(project, capsys, monkeypatch):
    pytest.importorskip("numba")
    project({
        "deep/__init__.py": "from deep.plain import double\nfrom deep.fast import compiled\n",
        "deep/plain.py": "def double(x):\n    return x * 2.0\n",
        "deep/fast.py": """
            from importlib import import_module
            fast = getattr(import_module("numba"), "njit")  # decided at run time, as in pvlib/spa.py

            @fast
            def second(x):
                return x * 1.5

            @fast
            def third(x):
                return x + 0.5

            @fast
            def fourth(x):
                return x - 0.5

            @fast
            def compiled(x):
                return second(x) + third(x) + fourth(x)
        """,
        "tests/test_deep.py": """
            from deep import compiled, double

            def test_double():
                assert double(3.0) == 6.0

            def test_compiled():
                assert compiled(1.0) == 3.5
        """,
    })
    whole = []
    plain_run = runner.Bench.run
    monkeypatch.setattr(runner.Bench, "run", lambda self, plan, *a, **k: (whole.append(1) if set(plan) == {"watch"} else None) or plain_run(self, plan, *a, **k))
    _, _, data = run(capsys, "deep", "--mistakes", "0")
    assert noticed(data) == {"double": (0.001, None)}
    assert data["compiled_not_checked"] == ["deep.fast:compiled", "deep.fast:fourth", "deep.fast:second", "deep.fast:third"]
    assert len(whole) <= 3


def test_a_result_that_cannot_be_changed_is_not_called_unnoticed(project, capsys):
    project({
        "lock.py": """
            from dataclasses import dataclass

            @dataclass
            class Handle:
                value: float

                def __copy__(self):
                    raise TypeError("a handle cannot be copied")

            def handle(x):
                return Handle(x * 2.0)

            def double(x):
                return x * 2.0
        """,
        "tests/test_lock.py": """
            from lock import double, handle

            def test_handle():
                assert handle(3.0)

            def test_double():
                assert double(3.0)
        """,
    })
    _, page, data = run(capsys, "lock", "--mistakes", "0")
    assert noticed(data) == {"double": (None, 1.0), "handle": (None, None)}
    assert data["result_could_not_be_changed"] == ["lock:handle"]
    assert "could not multiply, so nothing is known about them: `handle`" in page


def test_numba_messages_with_a_relative_path_are_understood():
    known = {"fast:inner": SimpleNamespace(file="/data/pkg/fast.py", line=3, end_line=9), "fast:other": SimpleNamespace(file="/data/pkg/fast.py", line=11, end_line=12)}
    check = SimpleNamespace(watch=list(known), package=SimpleNamespace(functions=known))
    message = "Untyped global name '__howwrong__'\n\nFile \"../../data/pkg/fast.py\", line 8:"
    assert runner.Check._compiled_after_all(check, {"failures": [{"message": message}]}) == {"fast:inner"}


def test_functions_for_users_are_listed_before_helpers():
    line = lambda missed, tests: {"largest_error_missed": missed, "tests": tests}
    loose = {"tank._solve:residual": line(1.0, 90), "tank.flow:_step": line(1.0, 70), "tank.flow:rate": line(0.1, 1), "tank.flow:level": line(1.0, 2), "tank.flow:Tank.__call__": line(1.0, 5)}
    assert report.worst_first(loose) == ["tank.flow:Tank.__call__", "tank.flow:level", "tank.flow:rate", "tank._solve:residual", "tank.flow:_step"]


def test_tests_that_cannot_run_twice_at_once_take_turns(project, capsys):
    project({
        "shared/__init__.py": "def half(x):\n    return x * 0.5\n",
        "tests/test_shared.py": """
            import os
            import time
            from shared import half

            def test_uses_one_fixed_folder():
                os.mkdir("only-one")
                try:
                    time.sleep(0.4)
                    assert half(3.0) == 1.5
                finally:
                    os.rmdir("only-one")
        """,
    })
    code, text, data = run(capsys, "shared", "--mistakes", "1")
    assert code == 0
    assert noticed(data) == {"half": (0.001, None)}
    assert data["tests_not_repeatable"] == []
    assert data["planted"]["noticed"] == 1


def test_a_test_that_is_not_found_again_is_not_a_witness(project, capsys, monkeypatch):
    """An example in a file outside the folder of the tests gets another name when pytest runs that file alone."""
    top = project({
        "outside/speed/__init__.py": "",
        "outside/speed/core.py": '''
            def to_kmh(v):
                """
                >>> to_kmh(10.0)
                36.0
                """
                return v * 3.6
        ''',
        "home/pytest.ini": "[pytest]\n",
        "home/tests/test_core.py": '''
            from speed.core import to_kmh

            def test_positive():
                assert to_kmh(10.0) > 0
        ''',
    })
    monkeypatch.chdir(top / "home")
    main(["check", "../outside/speed", "--tests", "tests", "../outside/speed", "--jobs", "2", "--mistakes", "0", "--json", "out.json", "--pytest-args", "--doctest-modules"])
    capsys.readouterr()
    data = json.loads((top / "home" / "out.json").read_text())
    noticed = data["functions"]["speed.core:to_kmh"]["smallest_error_noticed"] == 0.001
    assert noticed or data["tests_not_repeatable"]
