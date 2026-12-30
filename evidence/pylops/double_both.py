"""Which PyLops operators could return twice the right value, forward and adjoint, with every test green?

    python double_both.py folder_of_the_source_archive [jobs]        writes result.json

First all tests run once, to see which operator each test uses. Then one operator at a time returns twice the
right value in both directions, and the passing tests that use it run again until one of them fails.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT, JOBS = Path(sys.argv[1]).resolve(), int(sys.argv[2]) if len(sys.argv) > 2 else 2
TMP = Path(tempfile.mkdtemp(prefix="both-"))


def run(target, tests, stop, limit):
    out = TMP / f"{target.replace(':', '.') or 'all'}.json"
    names = out.with_suffix(".txt")
    names.write_text("\n".join(tests))
    env = dict(os.environ, BOTH_CLASS=target, BOTH_OUT=str(out), PYTHONPATH=str(HERE), PYTHONDONTWRITEBYTECODE="1",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MPLBACKEND="Agg")
    command = [sys.executable, "-m", "pytest", "-p", "both_plugin", "-p", "no:cacheprovider", "-q", "--no-header", "--tb=no",
               "--continue-on-collection-errors", *(["-x"] if stop else []), f"@{names}"]
    subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=limit)
    return json.loads(out.read_text())


def one(item):
    name, used = item
    forward, adjoint = (set(used.get(m, ())) & passing for m in ("_matvec", "_rmatvec"))
    if not forward & adjoint:
        return name, {"answer": "no passing test uses both directions"}
    got = run(name, sorted(forward | adjoint), stop=True, limit=900)
    failed = sorted(t for t, outcome in got["outcome"].items() if outcome == "failed")
    if failed:
        return name, {"answer": "noticed", "tests": len(forward | adjoint), "first": failed[0]}
    changed = [set(got["changed"][m]) for m in ("_matvec", "_rmatvec")]
    if not changed[0] & changed[1]:
        return name, {"answer": "no effect", "tests": len(forward | adjoint)}
    return name, {"answer": "not noticed", "tests": len(forward | adjoint), "tests_with_a_changed_result": len(changed[0] & changed[1]), "example": min(changed[0] & changed[1])}


started = time.time()
base = run("", ["pytests"], stop=False, limit=3000)
passing = {t for t, outcome in base["outcome"].items() if outcome == "passed"}
result = {"tests_passing": len(passing), "tests_failing_before_any_change": sorted({t.split("[")[0] for t, o in base["outcome"].items() if o == "failed"}), "operators": {}}
print(f"{len(passing)} tests pass", flush=True)
with ThreadPoolExecutor(JOBS) as pool:
    for name, row in pool.map(one, sorted(base["used"].items())):
        result["operators"][name] = row
        print(name, row["answer"], flush=True)
(HERE / "result.json").write_text(json.dumps(result, indent=1) + "\n")
answers = [r["answer"] for n, r in result["operators"].items() if not n.startswith("pylops.linearoperator:")]
print({a: answers.count(a) for a in sorted(set(answers))}, "without the helpers in pylops.linearoperator,", f"{time.time() - started:.0f} s")
