"""Run the project's own tests again and again, each time with one thing wrong, inside a time budget."""
from __future__ import annotations

import contextlib
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from . import faults as fault_module
from .numbers import difference, is_numerical
from .source import Package

RUNTIME = "_howwrong_runtime"
ERRORS = (0.001, 0.01, 0.1, 1.0)  # 0.1%, 1%, 10% and twice the right value
THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")


@dataclass
class FunctionResult:
    key: str
    tests: list[str] = field(default_factory=list)
    numerical: bool = False
    steady: bool = True
    seconds: float = 0.0
    errors: dict[float, bool | None] = field(default_factory=dict)  # error size -> noticed
    noticed_by: str | None = None
    unchanged: bool = False  # multiplying had no effect on any result, so nothing can be said
    faults: list[dict] = field(default_factory=list)
    available: int = 0

    @property
    def smallest_noticed(self) -> float | None:
        return min((size for size, noticed in self.errors.items() if noticed), default=None)

    @property
    def largest_missed(self) -> float | None:
        return max((size for size, noticed in self.errors.items() if noticed is False), default=None)


class Bench:
    """One project, one test command, many runs."""

    def __init__(self, package: Package, tests: list[str], pytest_args: list[str] | None = None, jobs: int = 1, deadline: float | None = None):
        self.package = package
        self.tests = tests
        self.pytest_args = pytest_args or []
        self.jobs = jobs
        self.deadline = deadline
        self.folder = Path(tempfile.mkdtemp(prefix="howwrong-"))
        # A private copy under another name, so that howwrong can also check itself.
        shutil.copytree(Path(__file__).parent, self.folder / RUNTIME, ignore=shutil.ignore_patterns("__pycache__"))
        self.runs = 0
        self._lock = threading.Lock()

    def close(self) -> None:
        shutil.rmtree(self.folder, ignore_errors=True)

    def __enter__(self) -> Bench:
        return self

    def __exit__(self, *_) -> None:
        self.close()

    def run(self, plan: dict, files: list[str] | None = None, stop: bool = True, timeout: float | None = None) -> dict:
        with self._lock:
            self.runs += 1
            number = self.runs
        out = self.folder / f"run{number}.json"
        plan_file = self.folder / f"plan{number}.json"
        plan_file.write_text(json.dumps({"modules": self.package.modules, "out": str(out), **plan}), encoding="utf-8")
        command = [sys.executable, "-m", "pytest", *(files or self.tests), *self.pytest_args]
        command += ["-p", f"{RUNTIME}.plugin", "-p", "no:cacheprovider", "-p", "no:randomly", "-q", "--no-header", "--tb=no", "--continue-on-collection-errors"]
        command += [f"--basetemp={self.folder / f'tmp{number}'}"]
        if importlib.util.find_spec("pytest_cov"):
            command += ["--no-cov"]
        if importlib.util.find_spec("xdist"):
            command += ["-n", "0"]
        if importlib.util.find_spec("hypothesis"):
            command += ["--hypothesis-seed=0"]
        if stop:
            command += ["-x"]
        env = dict(os.environ, HOWWRONG_PLAN=str(plan_file), PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", HYPOTHESIS_STORAGE_DIRECTORY=str(self.folder / f"tmp{number}-hypothesis"))
        env["PYTHONPATH"] = os.pathsep.join([str(self.folder), str(self.package.root)] + ([env["PYTHONPATH"]] if env.get("PYTHONPATH") else []))
        env["NUMBA_CACHE_DIR"] = str(self.folder / "numba")
        for name in THREADS:
            env.setdefault(name, "1")
        started = time.monotonic()
        process = subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", start_new_session=os.name == "posix")
        try:
            output, _ = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            if os.name == "posix":
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
            process.communicate()
            return {"status": "timeout", "seconds": time.monotonic() - started, "failures": [], "output": ""}
        finally:
            for leftover in (f"tmp{number}", f"tmp{number}-hypothesis"):
                shutil.rmtree(self.folder / leftover, ignore_errors=True)
            plan_file.unlink(missing_ok=True)
        data = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"failures": [], "tests": {}, "calls": {}, "results": {}}
        out.unlink(missing_ok=True)
        data["status"] = "done" if "exit" in data else "broken"
        data["seconds"] = time.monotonic() - started
        data["output"] = output
        return data

    def left(self) -> float:
        return float("inf") if self.deadline is None else self.deadline - time.monotonic()


def reached_by(calls: dict[str, int], tests: dict[str, dict]) -> list[str]:
    """Which tests can feel a change in a function, including shared fixtures and values computed at import."""
    found: set[str] = set()
    for context in calls:
        kind, _, name = context.partition(":")
        if kind == "test":
            found.add(name)
        elif kind == "fixture":
            found |= {test for test, info in tests.items() if name in info["fixtures"]}
        elif kind == "collect":
            found |= {test for test in tests if test.startswith(name)}
        else:
            found |= set(tests)
    return sorted(found & {t for t, info in tests.items() if info["outcome"] == "passed"})


def change(before: dict[str, list], after: dict[str, list]) -> tuple[bool, float | None]:
    """Did any result of the function change in the tests, and by how much at most?"""
    changed, largest = False, None
    for context, old in before.items():
        for a, b in zip(old, after.get(context, [])):
            gap = difference(a, b)
            if gap == 0.0:
                continue
            changed = True
            if gap is not None:
                largest = max(largest or 0.0, gap)
    return changed, largest


class Check:
    def __init__(self, bench: Bench, keys: list[str] | None = None, faults_per_function: int = 3, seed: int = 0, say=lambda text: None):
        self.bench = bench
        self.package = bench.package
        self.wanted = keys
        self.faults_per_function = faults_per_function
        self.seed = seed
        self.say = say
        self.functions: dict[str, FunctionResult] = {}
        self.untested: list[str] = []
        self.compiled: list[str] = []
        self.unchecked: list[str] = []
        self.unchanged: list[str] = []
        self.failing: list[str] = []
        self.unsteady: list[str] = []
        self.overlooked: list[str] = []
        self.unloadable: list[str] = []
        self.clashing: set[str] = set()
        self.tests: dict[str, dict] = {}
        self._turn = threading.Lock()
        self.baseline_seconds = 0.0
        self.seconds = 0.0

    def go(self) -> Check:
        started = time.monotonic()
        self._baseline()
        self._control()
        self._error_sizes()
        self._planted()
        self.unchanged = sorted(k for k, f in self.functions.items() if f.unchanged)
        for key in self.unchanged:  # "every test passed" says nothing when the result stayed the same
            self.functions[key].errors.clear()
        waiting = lambda f: (f.numerical and not f.errors and not f.unchanged) or (not f.numerical and f.available and not f.faults)
        self.unchecked = sorted(k for k, f in self.functions.items() if waiting(f))
        self.seconds = time.monotonic() - started
        return self

    def _baseline(self) -> None:
        known = self.package.functions
        watch = [k for k, f in known.items() if f.returns and not f.compiled and not f.is_generator]
        self.watch = watch
        self.say(f"Running the tests once to see which of {len(watch)} functions they reach.")
        base = self.bench.run({"watch": watch}, stop=False)
        files_seen: set[str] = set()
        while hidden := self._compiled_after_all(base):  # numba refuses the functions we watch
            files = {known[key].file for key in hidden}
            hidden |= {k for k in watch if known[k].file in files & files_seen}  # the same file again: leave it out as a whole
            files_seen |= files
            for key in hidden:
                known[key].compiled = True
            self.watch = watch = [k for k in watch if k not in hidden]
            base = self.bench.run({"watch": watch}, stop=False)
        if base["status"] != "done" or not base["tests"]:
            tail = "\n".join(base["output"].strip().splitlines()[-25:])
            problems = "\n".join(f["message"] for f in base["failures"][:2])
            raise SystemExit(f"howwrong: the tests could not be run.\n{problems}\n{tail}")
        self.base = base
        self.baseline_seconds = base["seconds"]
        self.tests = base["tests"]
        self.failing = sorted(t for t, info in self.tests.items() if info["outcome"] == "failed")
        self.unloadable = sorted({f["test"] for f in base["failures"] if f["when"] == "collect"})
        self.overlooked = self._overlooked()
        test_time = sum(info["seconds"] for info in self.tests.values())
        self.startup = max(0.5, base["seconds"] - test_time)
        keys = self.wanted if self.wanted is not None else list(known)
        for key in keys:
            info = known[key]
            if info.compiled:
                self.compiled.append(key)
                continue
            if key not in watch:
                continue
            tests = reached_by(base["calls"].get(key, {}), self.tests)
            if not tests:
                self.untested.append(key)
                continue
            result = FunctionResult(key, tests)
            result.numerical = any(is_numerical(s) for samples in base["results"].get(key, {}).values() for s in samples)
            result.seconds = self.startup + sum(self.tests[t]["seconds"] for t in tests)
            self.functions[key] = result

    def _compiled_after_all(self, run: dict) -> set[str]:
        """Functions that numba compiles although nothing in their own file says so."""
        found = set()
        for message in {f["message"] for f in run["failures"] if "__howwrong__" in f["message"]}:
            for name, line in re.findall(r'File "([^"]+)", line (\d+)', message):
                name = re.sub(r"^(\.\.?[/\\])+", "", name)  # numba writes paths relative to the current folder
                for key in self.watch:
                    info = self.package.functions[key]
                    if info.file.endswith(name) and info.line <= int(line) <= info.end_line:
                        found.add(key)
        return found

    def _overlooked(self) -> list[str]:
        """Files that look like tests by name but that pytest did not run, for example ``testfluxes.py``."""
        ran = {Path(info["file"]).resolve() for info in self.tests.values()}
        found = set()
        for argument in self.bench.tests:
            if Path(argument).is_dir():
                for file in Path(argument).rglob("*.py"):
                    looks = file.stem.lower().startswith("test") or file.stem.lower().endswith("test")
                    if looks and file.resolve() not in ran and not any(str(file).endswith(u) for u in self.unloadable) and re.search(r"^\s*(def test|class \w*Test)", file.read_text(encoding="utf-8", errors="replace"), re.M):
                        found.add(str(file))
        return sorted(found)

    def _files(self, tests: list[str]) -> list[str]:
        return sorted({self.tests[t]["file"] for t in tests})

    def _timeout(self, result: FunctionResult) -> float:
        return max(20.0, 6 * result.seconds * max(1, self.bench.jobs / 2))

    def _control(self) -> None:
        """The same run again, unchanged and in parallel. Tests that fail now cannot be trusted as witnesses."""
        copies = max(1, min(self.bench.jobs, 4))
        passing = [t for t, info in self.tests.items() if info["outcome"] == "passed"]
        plan = {"watch": self.watch, "select": passing}
        with ThreadPoolExecutor(copies) as pool:
            runs = list(pool.map(lambda _: self.bench.run(plan, self._files(passing), stop=False), range(copies)))

        def failed(runs: list[dict]) -> set[str]:
            return {f["test"] for run in runs for f in run["failures"]} & set(passing)

        shaky = failed(runs)
        lost = {t for run in runs if run["status"] == "done" for t in passing if t not in run["tests"]}  # pytest gave them another name this time
        if shaky and copies > 1:
            alone = failed([self.bench.run({"watch": [], "select": sorted(shaky)}, self._files(sorted(shaky)), stop=False)])
            self.clashing = shaky - alone
            shaky = alone
            if self.clashing:
                self.say(f"{len(self.clashing)} tests fail when two copies run at once. Runs that need them will take turns.")
        shaky |= lost
        self.unsteady = sorted(shaky)
        for result in self.functions.values():
            result.tests = [t for t in result.tests if t not in shaky]
            for run in runs:
                changed, _ = change(self.base["results"].get(result.key, {}), run["results"].get(result.key, {}))
                result.steady = result.steady and not changed
        for key in [k for k, r in self.functions.items() if not r.tests]:
            del self.functions[key]
            self.untested.append(key)

    def _pool(self, jobs: list, work) -> None:
        def one(job):
            if self.bench.left() > 0:
                work(job)

        with ThreadPoolExecutor(max(1, self.bench.jobs)) as pool:
            for done in [pool.submit(one, job) for job in jobs]:
                done.result()

    def _attempt(self, result: FunctionResult, plan: dict) -> dict:
        with self._turn if self.clashing.intersection(result.tests) else contextlib.nullcontext():
            return self.bench.run(plan, self._files(result.tests), timeout=self._timeout(result))

    def _noticed(self, run: dict) -> bool:
        return run["status"] != "done" or bool(run["failures"])

    def _error_sizes(self) -> None:
        todo = sorted((r for r in self.functions.values() if r.numerical), key=lambda r: r.seconds)
        self.say(f"Making the results of {len(todo)} numerical functions slightly wrong, one function at a time.")

        def measure(result: FunctionResult) -> None:
            def noticed(size: float) -> bool | None:
                if self.bench.left() <= 0:
                    return None
                plan = {"watch": [result.key], "select": result.tests, "scale": {"function": result.key, "factor": 1 + size}, "keep": 1}
                run = self._attempt(result, plan)
                answer = self._noticed(run)
                if answer is False and not run.get("changed", True):
                    result.unchanged = True
                    return None
                if answer and run["failures"]:
                    result.noticed_by = run["failures"][0]["test"]
                result.errors[size] = answer
                return answer

            at_ten = noticed(0.1)
            if at_ten is False:
                noticed(1.0)
            elif at_ten and noticed(0.01):
                noticed(0.001)

        self._pool(todo, measure)

    def _planted(self) -> None:
        if self.faults_per_function <= 0:
            return
        sources: dict[str, str] = {}
        rounds: list[list[tuple[FunctionResult, fault_module.Fault]]] = [[] for _ in range(self.faults_per_function)]
        for result in sorted(self.functions.values(), key=lambda r: r.seconds):
            file = self.package.functions[result.key].file
            if file not in sources:
                sources[file] = Path(file).read_text(encoding="utf-8")
            found = fault_module.candidates(sources[file], result.key)
            result.available = len(found)
            for number, fault in enumerate(fault_module.choose(found, self.seed)[: self.faults_per_function]):
                rounds[number].append((result, fault))
        self.say(f"Planting {sum(map(len, rounds))} small mistakes, one at a time.")

        def attempt(job: tuple[FunctionResult, fault_module.Fault]) -> None:
            result, fault = job
            plan = {"watch": [result.key], "select": result.tests, "fault": fault.as_dict(), "keep": 100000}
            run = self._attempt(result, plan)
            entry = fault.as_dict()
            before = self.base["results"].get(result.key, {})
            changed, largest = change(before, run.get("results", {}).get(result.key, {})) if result.steady else (None, None)
            entry["change"] = largest
            if self._noticed(run):
                first = run["failures"][0] if run["failures"] else {"type": run["status"], "test": None}
                entry["outcome"] = "noticed" if first["type"] in ("AssertionError", "Failed") else "crashed"
                entry["test"], entry["error"] = first["test"], first["type"]
            else:
                entry["outcome"] = "not run" if not run["hits"] else "no effect" if changed is False else "missed"
            result.faults.append(entry)

        for jobs in rounds:
            self._pool(jobs, attempt)
        for result in self.functions.values():
            result.faults.sort(key=lambda f: (f["line"], f["node"], f["action"]))
