"""summary.py names FOLDER: all formulas of PySDM. summary.py plan FOLDER: one job for each formula that a passing test calls.
summary.py table FOLDER: the answers as CSV."""
import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "pysdm"))
from check import formulas  # noqa: E402

what, folder = sys.argv[1], pathlib.Path(sys.argv[2])
if what == "names":
    for file in sorted((folder / "PySDM" / "physics").rglob("*.py")):
        for name in formulas(file.read_text(encoding="utf-8"), file.relative_to(folder).as_posix()):
            print(name)
elif what == "plan":
    calls, passed, seconds = {}, set(), {}
    for file in (folder / "rec").glob("*.json"):
        answer = json.loads(file.read_text(encoding="utf-8"))
        passed.update(answer["passed"])
        seconds.update(answer["seconds"])
        for name, tests in answer["calls"].items():
            calls.setdefault(name, set()).update(tests)
    jobs = {name: sorted(tests & passed, key=lambda t: (seconds[t], t)) for name, tests in sorted(calls.items()) if tests & passed}
    for i, (name, tests) in enumerate(jobs.items()):
        (folder / "twice" / f"{i:03d}.args").write_text("\n".join(tests), encoding="utf-8")
        (folder / "twice" / f"{i:03d}.name").write_text(name, encoding="utf-8")
    print(f"{len(passed)} passing tests, {len(jobs)} formulas")
else:
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["formula", "unit tests that call it", "with twice the right value"])
    for args in sorted((folder / "twice").glob("*.args")):
        result = args.with_suffix(".json")
        if not result.exists():
            answer = "not measured"
        else:
            answer = json.loads(result.read_text(encoding="utf-8"))
            answer = "a test fails" if answer["failed"] else "every test passes" if answer["changed"] else "result is 0, true or false, or undefined in the tests"
        name = args.with_suffix(".name").read_text(encoding="utf-8").replace("PySDM.physics.", "")
        out.writerow([name, len(args.read_text(encoding="utf-8").split("\n")), answer])
