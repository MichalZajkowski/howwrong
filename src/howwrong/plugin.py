"""pytest plugin that runs inside the project's own test process.

It loads the package from its normal files, changes one thing in memory and writes down what the tests did.
Files on disk are never changed.
"""
from __future__ import annotations

import ast
import importlib.machinery
import importlib.util
import json
import os
import random
import sys
import time

import pytest

from .faults import Fault, plant
from .numbers import difference, sample, scaled
from .source import inner_statements, is_extra, own_returns



def _plan() -> dict:
    file = os.environ.get("HOWWRONG_PLAN")
    if not file:
        return {}
    with open(file, encoding="utf-8") as handle:
        return json.load(handle)


PLAN = _plan()
CALLS_PER_TEST = 4


class State:
    context = "import"
    importing = 0
    calls: dict[str, dict[str, int]] = {}
    results: dict[str, dict[str, list]] = {}
    kept: dict[str, int] = {}
    hits = 0  # how often the planted mistake was executed
    changed = False  # did multiplying change any result? Zero, NaN and unknown types stay as they are
    tests: dict[str, dict] = {}
    failures: list[dict] = []
    root = ""


WATCH = set(PLAN.get("watch", ()))
SCALE = PLAN.get("scale") or {}
FAULT = PLAN.get("fault")
KEEP = PLAN.get("keep", 60)
TOUCHED = {key.split(":", 1)[0] for key in WATCH} | ({FAULT["function"].split(":", 1)[0]} if FAULT else set())


def record(key: str, value):
    """Every watched ``return`` passes through here."""
    context = "import" if State.importing else State.context
    seen = State.calls.setdefault(key, {})
    count = seen[context] = seen.get(context, 0) + 1
    if SCALE and SCALE["function"] == key:
        look = not State.changed and (count <= 1000 or count % 100 == 0)
        right = sample(value) if look else None
        value = scaled(value, SCALE["factor"])
        if look and difference(right, sample(value)) != 0:
            State.changed = True
    if count <= CALLS_PER_TEST and State.kept.get(key, 0) < KEEP:
        State.kept[key] = State.kept.get(key, 0) + 1
        State.results.setdefault(key, {}).setdefault(context, []).append(sample(value))
    return value


def hit(value):
    """Marks the planted mistake, to tell "no test runs this line" from "no test noticed"."""
    State.hits += 1
    return value


def instrument(source: str | bytes, module: str) -> ast.Module:
    tree = ast.parse(source)
    if FAULT and FAULT["function"].split(":", 1)[0] == module:
        plant(tree, Fault(**FAULT), marker="__howwrong_hit__")

    def visit(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                visit(node.body, f"{prefix}{node.name}.")
            elif isinstance(node, (ast.If, ast.Try)):
                visit(inner_statements(node), prefix)
            elif isinstance(node, ast.FunctionDef) and not is_extra(node):
                key = f"{module}:{prefix}{node.name}"
                if key in WATCH:
                    for ret in own_returns(node):
                        call = ast.Call(ast.Name("__howwrong__", ast.Load()), [ast.Constant(key), ret.value], [])
                        ret.value = ast.copy_location(call, ret.value)
                        ast.fix_missing_locations(ret)

    visit(tree.body, "")
    return tree


class Loader(importlib.machinery.SourceFileLoader):
    def get_code(self, fullname):
        path = self.get_filename(fullname)
        return compile(instrument(self.get_data(path), fullname), path, "exec", dont_inherit=True)

    def exec_module(self, module):
        module.__dict__.update(__howwrong__=record, __howwrong_hit__=hit)
        State.importing += 1
        try:
            super().exec_module(module)
        finally:
            State.importing -= 1


class Finder:
    @staticmethod
    def find_spec(fullname, path=None, target=None):
        file = PLAN["modules"].get(fullname)
        if file is None:
            return None
        inside = [os.path.dirname(file)] if os.path.basename(file) == "__init__.py" else None
        kind = Loader if fullname in TOUCHED else importlib.machinery.SourceFileLoader
        return importlib.util.spec_from_file_location(fullname, file, loader=kind(fullname, file), submodule_search_locations=inside)


if PLAN:
    already = [name for name in PLAN["modules"] if name in sys.modules]
    for name in already:
        del sys.modules[name]
    sys.meta_path.insert(0, Finder)


@pytest.hookimpl(hookwrapper=True)
def pytest_make_collect_report(collector):
    before, State.context = State.context, f"collect:{collector.nodeid}"
    yield
    State.context = before


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(config, items):
    State.root = str(config.rootpath)
    chosen = PLAN.get("select")
    if chosen is not None:
        chosen = set(chosen)
        dropped = [item for item in items if item.nodeid not in chosen]
        items[:] = [item for item in items if item.nodeid in chosen]
        if dropped:
            config.hook.pytest_deselected(items=dropped)
    for item in items:
        State.tests[item.nodeid] = {
            "file": str(getattr(item, "path", item.fspath)),
            "fixtures": sorted(getattr(item, "fixturenames", ())),
            "outcome": None,
            "seconds": 0.0,
        }


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item):
    before, State.context = State.context, f"test:{item.nodeid}"
    if PLAN:  # the same random numbers in every run, so that two runs can be compared
        random.seed(0)
        if "numpy" in sys.modules:
            sys.modules["numpy"].random.seed(0)
    yield
    State.context = before


@pytest.hookimpl(hookwrapper=True)
def pytest_fixture_setup(fixturedef, request):
    before = State.context
    if fixturedef.scope != "function":
        State.context = f"fixture:{fixturedef.argname}"
    yield
    State.context = before


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    entry = State.tests.get(item.nodeid)
    if entry is None:
        return
    entry["seconds"] += report.duration
    if report.failed:
        entry["outcome"] = "failed"
        kind = call.excinfo.typename if call.excinfo else "Failed"
        message = str(call.excinfo.value).strip() if call.excinfo else str(report.longrepr)
        State.failures.append({"test": item.nodeid, "when": report.when, "type": kind, "message": message[:2000]})
    elif entry["outcome"] is None:
        if report.skipped:
            entry["outcome"] = "skipped"
        elif report.when == "call":
            entry["outcome"] = "passed"


def pytest_collectreport(report):
    if report.failed:
        text = str(report.longrepr).strip()
        State.failures.append({"test": report.nodeid, "when": "collect", "type": "CollectError", "message": text[-2000:]})


def pytest_sessionfinish(session, exitstatus):
    if not PLAN.get("out"):
        return
    data = {
        "exit": int(exitstatus),
        "root": State.root or str(session.config.rootpath),
        "tests": State.tests,
        "failures": State.failures,
        "calls": State.calls,
        "results": State.results,
        "hits": State.hits,
        "changed": State.changed,
        "finished": time.time(),
    }
    temporary = PLAN["out"] + ".part"
    with open(temporary, "w", encoding="utf-8") as file:
        json.dump(data, file)
    os.replace(temporary, PLAN["out"])
