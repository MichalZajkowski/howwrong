"""pytest plugin for PySDM: records which unit test calls which formula, or multiplies the result of one formula in memory.

PySDM builds its formulas from the static methods in PySDM/physics. With NUMBA_DISABLE_JIT=1 they run as plain Python, so a result can be changed. No file is touched.
HW_WATCH: names of formulas, one per line, such as PySDM.physics.latent_heat_vapourisation.kirchhoff:Kirchhoff.lv
HW_FACTOR: without it the calls are recorded, with it the result of the first formula in HW_WATCH is multiplied
HW_OUT: file for the answer (JSON)
"""
import functools
import importlib
import json
import os

import numpy as np
import pytest

import PySDM.formulae
from PySDM.physics import dimensional_analysis

WATCH = os.environ["HW_WATCH"].split("\n")
FACTOR = float(os.environ["HW_FACTOR"]) if os.environ.get("HW_FACTOR") else None
calls, passed, failed, seconds = {}, set(), set(), {}
state = {"test": None, "changed": 0}
methods = {}


def _scale(result):
    if isinstance(result, tuple):
        return tuple(_scale(r) for r in result)
    if getattr(result, "dtype", type(result)) == bool:
        return result
    return result * FACTOR


def _differs(new, old):
    try:
        new, old = (np.asarray(getattr(value, "magnitude", value), dtype=float) for value in (new, old))
        return not np.array_equal(new, old, equal_nan=True)
    except (TypeError, ValueError):
        return True


def _watched(name, function):
    """the same function, but its calls are recorded or its result is multiplied"""

    @functools.wraps(function)
    def run(*args, **kwargs):
        result = function(*args, **kwargs)
        if state["test"]:
            calls.setdefault(name, set()).add(state["test"])
        if FACTOR is None or name != WATCH[0]:
            return result
        new = _scale(result)
        state["changed"] += _differs(new, result)
        return new

    return run


# the static methods themselves: some tests and the JAX backend call them
for _name in WATCH:
    _module, _, _path = _name.partition(":")
    _class, _, _method = _path.partition(".")
    _owner = getattr(importlib.import_module(_module), _class)
    methods[_name] = getattr(_owner, _method)
    setattr(_owner, _method, staticmethod(_watched(_name, methods[_name])))


# the formulas that PySDM builds from them
def _patch(module):
    original = module._formula  # pylint: disable=protected-access

    def _formula(func, *args, **kwargs):
        name = f"{func.__module__}:{func.__qualname__}"
        if name not in methods:
            return original(func, *args, **kwargs)
        return _watched(name, original(methods[name], *args, **kwargs))

    module._formula = _formula  # pylint: disable=protected-access


_patch(PySDM.formulae)
_reload = dimensional_analysis.reload  # the checks of units load the module again, so the change has to be made again


def _reload_and_patch(module):
    fresh = _reload(module)
    if module.__name__ == "PySDM.formulae":
        _patch(fresh)
    return fresh


dimensional_analysis.reload = _reload_and_patch


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item):
    state["test"] = item.nodeid
    try:
        return (yield)
    finally:
        state["test"] = None


def pytest_runtest_logreport(report):
    seconds[report.nodeid] = seconds.get(report.nodeid, 0) + report.duration
    if report.failed:
        failed.add(report.nodeid)
    elif report.when == "call" and report.passed and not hasattr(report, "wasxfail"):
        passed.add(report.nodeid)


def pytest_sessionfinish():
    answer = {
        "calls": {name: sorted(tests) for name, tests in calls.items()},
        "changed": state["changed"],
        "passed": sorted(passed - failed),
        "failed": sorted(failed),
        "seconds": seconds,
    }
    with open(os.environ["HW_OUT"], "w", encoding="utf-8") as file:
        json.dump(answer, file)
