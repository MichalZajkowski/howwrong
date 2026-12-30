"""pytest plugin: makes the forward and the adjoint of one PyLops operator wrong by the same factor.

BOTH_CLASS   the operator, for example pylops.basicoperators.flip:Flip (empty: change nothing, only record)
BOTH_FACTOR  the factor, 2 when left out
BOTH_OUT     file for the outcome of the tests, which tests used which operator, and where a result really changed
"""
import functools
import json
import os

import pylops
import pytest

TARGET, FACTOR, OUT = os.environ.get("BOTH_CLASS", ""), float(os.environ.get("BOTH_FACTOR", "2")), os.environ.get("BOTH_OUT")
USED: dict[str, dict[str, set]] = {}
CHANGED: dict[str, set] = {"_matvec": set(), "_rmatvec": set()}
OUTCOME: dict[str, str] = {}
CURRENT = {"test": "import"}


def _all(cls):
    for sub in cls.__subclasses__():
        yield sub
        yield from _all(sub)


def _wrap(cls, name):
    key = f"{cls.__module__}:{cls.__name__}"
    original = cls.__dict__[name]

    @functools.wraps(original)
    def changed(self, x, *args, **kwargs):
        out = original(self, x, *args, **kwargs)
        USED.setdefault(key, {}).setdefault(name, set()).add(CURRENT["test"])
        if key != TARGET:
            return out
        if abs(out).max() > 0:
            CHANGED[name].add(CURRENT["test"])
        return out * FACTOR

    setattr(cls, name, changed)


for operator in dict.fromkeys(_all(pylops.LinearOperator)):
    if operator.__module__.startswith("pylops") and "_matvec" in operator.__dict__ and "_rmatvec" in operator.__dict__:
        for method in ("_matvec", "_rmatvec"):
            _wrap(operator, method)
        USED.setdefault(f"{operator.__module__}:{operator.__name__}", {})


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item):
    CURRENT["test"] = item.nodeid
    yield
    CURRENT["test"] = "other"


def pytest_runtest_logreport(report):
    if report.failed:
        OUTCOME[report.nodeid] = "failed"
    elif report.when == "call" and report.passed:
        OUTCOME.setdefault(report.nodeid, "passed")


def pytest_sessionfinish(session, exitstatus):
    if OUT:
        with open(OUT, "w", encoding="utf-8") as file:
            json.dump({"outcome": OUTCOME, "used": {k: {m: sorted(t) for m, t in v.items()} for k, v in USED.items()},
                       "changed": {m: sorted(t) for m, t in CHANGED.items()}}, file)
