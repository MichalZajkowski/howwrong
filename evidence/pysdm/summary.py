"""summary.py plan FOLDER: one job for each formula that a passing test calls. summary.py table FOLDER: the answers as CSV."""
import csv, glob, json, os, re, sys

what, folder = sys.argv[1:]
if what == "plan":
    calls, passed = {}, set()
    for file in glob.glob(f"{folder}/rec/*.json"):
        d = json.load(open(file))
        passed |= set(d["passed"])
        for test, names in d["calls"].items():
            for name in names: calls.setdefault(name, set()).add(test)
    jobs = [(name, sorted(tests & passed)) for name, tests in sorted(calls.items()) if tests & passed]
    for i, (name, tests) in enumerate(jobs):
        open(f"{folder}/twice/{i:03d}.args", "w").write("\n".join(tests))
        open(f"{folder}/twice/{i:03d}.name", "w").write(name)
    print(f"{len(passed)} passing tests, {len(jobs)} formulas")
else:
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["formula", "unit tests that call it", "with twice the right value"])
    for args in sorted(glob.glob(f"{folder}/twice/*.args")):
        base = args[:-5]
        log = open(base + ".log").read()
        if not os.path.exists(base + ".json"): answer = "not measured"
        elif re.search(r"\d+ (failed|error)", log): answer = "a test fails"
        elif not json.load(open(base + ".json"))["used"]: answer = "result is 0 or true/false in the tests"
        else: answer = "every test passes"
        out.writerow([open(base + ".name").read().replace("PySDM.physics.", ""), len(open(args).read().split("\n")), answer])
