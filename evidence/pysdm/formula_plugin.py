"""pytest plugin for PySDM: records which formula each test calls, or multiplies the result of one formula in memory.

NUMBA_DISABLE_JIT=1 is needed: then PySDM runs its formulas as plain Python and a result can be changed.
HW_TARGET is the formula, such as PySDM.physics.latent_heat_vapourisation.kirchhoff:Kirchhoff.lv, HW_FACTOR the factor, HW_OUT a file for the answer.
"""
import functools, json, os
import numpy as np
import pytest
import PySDM.formulae as F
import PySDM.physics.dimensional_analysis as units

TARGET, FACTOR, OUT = os.environ.get("HW_TARGET"), float(os.environ.get("HW_FACTOR", "1")), os.environ.get("HW_OUT")
calls, used, current, passed, failed = {}, 0, None, set(), set()


def patch(module):
    original = module._formula

    def _formula(func, constants, dimensional_analysis, **kw):
        made = original(func, constants=constants, dimensional_analysis=dimensional_analysis, **kw)
        name = f"{func.__module__}:{func.__qualname__}"
        if TARGET is not None and name != TARGET: return made

        @functools.wraps(func)
        def run(*args, **kwargs):
            global used
            result = made(*args, **kwargs)
            if TARGET is None:
                if current: calls.setdefault(current, set()).add(name)
                return result
            changed = tuple(r * FACTOR for r in result) if isinstance(result, tuple) else result * FACTOR
            plain = lambda x: np.asarray(getattr(x, "magnitude", x), dtype=float)
            try:
                if not np.array_equal(plain(changed), plain(result), equal_nan=True): used += 1
            except (TypeError, ValueError): used += 1
            return changed
        return run
    module._formula = _formula


patch(F)
_reload = units.reload  # the check of units loads the module again, so the change has to be made again


def reload(module):
    fresh = _reload(module)
    if module.__name__ == "PySDM.formulae": patch(fresh)
    return fresh


units.reload = reload


@pytest.hookimpl(wrapper=True)
def pytest_runtest_protocol(item):
    global current
    current = item.nodeid
    try: return (yield)
    finally: current = None


def pytest_runtest_logreport(report):
    if report.failed: failed.add(report.nodeid)
    elif report.when == "call" and report.passed and not hasattr(report, "wasxfail"): passed.add(report.nodeid)


def pytest_sessionfinish(session):
    if OUT:
        with open(OUT, "w") as f: json.dump({"calls": {k: sorted(v) for k, v in calls.items()}, "used": used, "passed": sorted(passed - failed), "failed": sorted(failed)}, f)
