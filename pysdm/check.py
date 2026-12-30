"""How wrong could a formula of PySDM be before a unit test notices?

Run it in the root folder of PySDM, in the environment where its unit tests run:

    python check.py --base main          the formulas in PySDM/physics that differ from the branch main
    python check.py --only PySDM.physics.latent_heat_vapourisation.kirchhoff:Kirchhoff.lv

It runs the unit tests once to see which of them call the formula. Then it makes the result of the formula
100% too high in memory and runs these tests again, and goes on with 10%, 1% and 0.1% for as long as a test notices.
No file is changed and no AI model is used.
"""

import argparse
import ast
import concurrent.futures
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
SIZES = (("100%", 2.0), ("10%", 1.1), ("1%", 1.01), ("0.1%", 1.001))
NO_TIME, TOO_SLOW = "no time left", "too slow"


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def formulas(source, path):
    """{name: code without the docstring} of the static methods in one file"""
    module = path.removesuffix(".py").replace("/", ".")
    found = {}
    for cls in ast.parse(source).body:
        for func in cls.body if isinstance(cls, ast.ClassDef) else []:
            if isinstance(func, ast.FunctionDef) and any(getattr(d, "id", "") == "staticmethod" for d in func.decorator_list):
                body = func.body[1:] if ast.get_docstring(func) is not None else func.body
                found[f"{module}:{cls.name}.{func.name}"] = "\n".join(ast.dump(node) for node in [func.args, *body])
    return found


def changed_formulas(base):
    try:
        base = git("merge-base", base, "HEAD").strip()
    except subprocess.CalledProcessError:
        pass  # a copy without history: compare with the revision itself
    names = []
    for path in git("diff", "--name-only", "--diff-filter=d", base, "HEAD", "--", "PySDM/physics").split():
        if path.endswith(".py"):
            try:
                before = formulas(git("show", f"{base}:{path}"), path)
            except subprocess.CalledProcessError:
                before = {}  # a new file
            after = formulas(git("show", f"HEAD:{path}"), path)
            names += [name for name, code in after.items() if before.get(name) != code]
    return names


def groups(tests, seconds, number):
    """[(duration, tests)]: groups that take about the same time"""
    parts = [[0.0, []] for _ in range(max(1, min(number, len(tests))))]
    for test in sorted(tests, key=lambda t: -seconds.get(t, 0)):
        lightest = min(parts, key=lambda part: part[0])
        lightest[0] += seconds.get(test, 0) + 0.05
        lightest[1].append(test)
    return parts


class Check:
    def __init__(self, names, tests, jobs, budget):
        self.names, self.tests, self.jobs = names, tests, jobs
        self.start = time.monotonic()
        self.end = self.start + budget
        self.folder = pathlib.Path(tempfile.mkdtemp(prefix="howwrong"))
        self.seconds = {}
        self.late = 0

    def left(self):
        return self.end - time.monotonic()

    def pytest(self, label, tests, watch, factor=None, limit=float("inf")):
        """runs these tests in a process of their own; returns what the plugin wrote, NO_TIME or TOO_SLOW"""
        if self.left() < 5:
            return NO_TIME
        out, args = self.folder / f"{label}.json", self.folder / f"{label}.args"
        args.write_text("\n".join(tests), encoding="utf-8")
        env = {
            **os.environ,
            "NUMBA_DISABLE_JIT": "1",
            "JAX_PLATFORMS": "cpu",
            "PYTHONPATH": os.pathsep.join([str(HERE), os.environ.get("PYTHONPATH", "")]),
            "HW_WATCH": "\n".join(watch),
            "HW_FACTOR": "" if factor is None else str(factor),
            "HW_OUT": str(out),
        }
        command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "formulas", f"@{args}"]
        with open(self.folder / f"{label}.log", "w", encoding="utf-8") as log:
            try:
                subprocess.run(
                    command + ([] if factor is None else ["-x"]),
                    env=env, stdout=log, stderr=subprocess.STDOUT, timeout=min(self.left(), limit), check=False,
                )
            except subprocess.TimeoutExpired:
                return TOO_SLOW if self.left() > 5 else NO_TIME
        if not out.exists():
            raise SystemExit(f"pytest stopped early:\n{(self.folder / f'{label}.log').read_text(encoding='utf-8')[-2000:]}")
        return json.loads(out.read_text(encoding="utf-8"))

    def record(self, pool):
        """{formula: passing unit tests that call it}"""
        files = sorted(str(path) for path in pathlib.Path(self.tests).rglob("test_*.py"))
        parts = [part for part in (files[i :: 6 * self.jobs] for i in range(6 * self.jobs)) if part]
        answers = list(pool.map(lambda job: self.pytest(f"record{job[0]}", job[1], self.names), enumerate(parts)))
        self.late = sum(a == NO_TIME for a in answers)
        answers = [a for a in answers if a != NO_TIME]
        self.seconds = {test: s for a in answers for test, s in a["seconds"].items()}
        return {name: sorted({t for a in answers for t in a["calls"].get(name, []) if t in a["passed"]}) for name in self.names}

    def measure(self, pool, name, tests):
        row = {"formula": name, "tests": len(tests), "passes": None, "noticed": None, "by": None, "note": ""}
        if not tests:
            return {**row, "note": "no unit test calls it"}
        parts = groups(tests, self.seconds, self.jobs)
        for size, factor in SIZES:
            label = f"{name.replace(':', '.')}_{size}"
            jobs = [(f"{label}_{i}", part, 60 + 4 * usual) for i, (usual, part) in enumerate(parts)]
            answers = list(pool.map(lambda job: self.pytest(job[0], job[1], [name], factor, job[2]), jobs))
            failed = [a["failed"][0].split("::")[-1] for a in answers if isinstance(a, dict) and a["failed"]]
            if failed or TOO_SLOW in answers:
                row["noticed"], row["by"] = size, failed[0] if failed else None
            elif NO_TIME in answers:
                row["note"] = "the time was up"
                break
            elif not any(a["changed"] for a in answers):
                row["note"] = "its result is 0, true or false, or not a number in these tests"
                break
            else:
                row["passes"] = size
                break
        return row

    def run(self):
        with concurrent.futures.ThreadPoolExecutor(self.jobs) as pool:
            calls = self.record(pool)
            return [self.measure(pool, name, calls[name]) for name in self.names]


def page(rows, seconds, late=0):
    lines = ["### How wrong could a changed formula be before a unit test notices?", ""]
    if not rows:
        return "\n".join(lines + ["This change touches no formula in `PySDM/physics`.", ""])
    lines += ["| Formula | Unit tests that call it | Passes every unit test | A unit test notices |", "|---|---:|---|---|"]
    for row in rows:
        passes = row["note"] or {None: "nothing from 0.1% up", "100%": "**twice the right value**"}.get(row["passes"], f"**{row['passes']} too high**")
        by = f" (`{row['by']}`)" if row["by"] else ", because a test no longer ends" if row["noticed"] else ""
        notices = f"{row['noticed']} too high{by}" if row["noticed"] else ""
        lines.append(f"| `{row['formula'].replace('PySDM.physics.', '')}` | {row['tests']} | {passes} | {notices} |")
    lines += [
        "",
        "The result of one formula at a time was made 100%, 10%, 1% and 0.1% too high in memory, and the unit tests that call it ran again. "
        "**This does not mean that a formula is wrong.** It shows how large a mistake in it no unit test would notice. "
        "One known value, for example from a paper, compared with a small tolerance, usually closes such a gap.",
        "",
        f"The longer smoke tests are not part of this. It took {seconds / 60:.0f} minutes. "
        + (f"{late} groups of unit tests did not end in time and are missing here. " if late else "")
        + "Made with [howwrong](https://github.com/MichalZajkowski/howwrong/tree/main/pysdm).",
        "",
    ]
    return "\n".join(lines)


def duration(text):
    return float(text[:-1]) * {"s": 1, "m": 60}[text[-1]]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", default="origin/main", help="git revision to compare with")
    parser.add_argument("--only", nargs="+", help="check these formulas instead")
    parser.add_argument("--tests", default="tests/unit_tests")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    parser.add_argument("--budget", type=duration, default="15m", help="no test run starts after this time, for example 15m")
    parser.add_argument("--summary", help="add the page to this file")
    parser.add_argument("--json", help="write the numbers to this file")
    args = parser.parse_args()
    check = Check(args.only or changed_formulas(args.base), args.tests, args.jobs, args.budget)
    rows = check.run() if check.names else []
    text = page(rows, time.monotonic() - check.start, check.late)
    print(text)
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as file:
            file.write(text)
    if args.json:
        pathlib.Path(args.json).write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
