"""One page a person can read in two minutes, and a JSON file with everything."""
from __future__ import annotations

from .runner import ERRORS, Check

ROWS = 12
NAMES = {0.001: "0.1%", 0.01: "1%", 0.1: "10%", 1.0: "100% (twice the right value)"}


def percent(value: float | None) -> str:
    if value is None:
        return "changed, size unknown"
    if value >= 10:
        return f"more than {10 ** (len(str(int(value))) - 1) * 100:,}%"
    if value < 0.0001:
        return "less than 0.01%"
    return f"{value * 100:.2g}%" if value < 0.1 else f"{value * 100:.0f}%"


def _name(key: str, package: str) -> str:
    module, function = key.split(":", 1)
    short = module.removeprefix(package).lstrip(".")
    return f"`{short}.{function}`" if short else f"`{function}`"


def _duration(seconds: float) -> str:
    return f"{seconds:.0f} s" if seconds < 90 else f"{seconds / 60:.0f} min"


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def _more(total: int, shown: int = ROWS) -> list[str]:
    return [f"| ... and {total - shown} more in the JSON file | | |"] if total > shown else []


def _list(keys: list[str], package: str, limit: int = 15) -> str:
    text = ", ".join(_name(k, package) for k in keys[:limit])
    return text + (f" and {len(keys) - limit} more" if len(keys) > limit else "")


def summary(check: Check, repeats: dict[str, dict[str, list[str]]]) -> dict:
    functions = {}
    for key, result in sorted(check.functions.items()):
        functions[key] = {
            "tests": len(result.tests),
            "numerical": result.numerical,
            "smallest_error_noticed": result.smallest_noticed,
            "largest_error_missed": result.largest_missed,
            "first_test_to_notice": result.noticed_by,
            "planted": result.faults,
        }
    planted = [f for r in check.functions.values() for f in r.faults]
    measured = [r for r in check.functions.values() if r.errors]
    return {
        "package": check.package.name,
        "tests_passing": sum(t["outcome"] == "passed" for t in check.tests.values()),
        "tests_failing_before_any_change": check.failing,
        "tests_not_repeatable": check.unsteady,
        "test_files_not_run": check.overlooked,
        "test_files_not_loaded": check.unloadable,
        "seconds": round(check.seconds, 1),
        "runs": check.bench.runs,
        "error_sizes_tried": list(ERRORS),
        "functions_measured": len(measured),
        "functions_that_may_be_10_percent_wrong": sum((r.largest_missed or 0) >= 0.1 for r in measured),
        "planted": {
            name: sum(f["outcome"] == name for f in planted) for name in ("noticed", "crashed", "missed", "not run", "no effect")
        },
        "tests_that_repeat_the_formula": repeats,
        "functions": functions,
        "no_test_runs": sorted(check.untested),
        "compiled_not_checked": sorted(check.compiled),
        "result_could_not_be_changed": check.unchanged,
        "out_of_time": check.unchecked,
    }


def worst_first(loose: dict) -> list[str]:
    """Functions for users of the package come before helpers with a leading underscore, then the largest unnoticed error."""
    helper = lambda key: any(part.startswith("_") and not part.startswith("__") for part in key.replace(":", ".").split("."))
    return sorted(loose, key=lambda k: (helper(k), -loose[k]["largest_error_missed"], -loose[k]["tests"], k))


def markdown(data: dict) -> str:
    package = data["package"]
    functions = data["functions"]
    measured = {k: f for k, f in functions.items() if f["smallest_error_noticed"] is not None or f["largest_error_missed"] is not None}
    loose = {k: f for k, f in measured.items() if (f["largest_error_missed"] or 0) >= 0.1}
    out = ["# How wrong could the results be before a test notices?", ""]
    out.append(f"`{package}`: {data['tests_passing']} passing tests, {data['runs']} test runs in {_duration(data['seconds'])}.")
    out.append("")
    if measured:
        out.append(f"**{len(loose)} of {len(measured)} checked functions could return a result that is 10% wrong, and every test would still pass.**")
        out += ["", "| Smallest error in the result that a test notices | Functions |", "|---|---|"]
        for size in ERRORS:
            count = sum(f["smallest_error_noticed"] == size for f in measured.values())
            out.append(f"| {NAMES[size]} | {count} |")
        out.append(f"| none, even twice the right value passes | {sum(f['smallest_error_noticed'] is None for f in measured.values())} |")
    else:
        out.append("**No function that returns real numbers was run by a passing test, so there was nothing to measure.**")
    if loose:
        out += ["", "## Results that can be 10% wrong", "", "| Function | A result this wrong still passes | Tests that run it |", "|---|---|---|"]
        ordered = worst_first(loose)
        out += [f"| {_name(k, package)} | {NAMES[loose[k]['largest_error_missed']]} | {loose[k]['tests']} |" for k in ordered[:ROWS]] + _more(len(ordered))

    planted = data["planted"]
    total = sum(planted.values())
    if total:
        noticed = planted["noticed"] + planted["crashed"]
        out += ["", "## Small mistakes planted in the formulas", ""]
        out.append(
            f"{total} planted, {noticed} noticed, **{planted['missed']} changed a result and no test noticed**. "
            f"{planted['not run']} sit in lines that no test runs, {planted['no effect']} did not change any result in the tests."
        )
        missed = [(k, f) for k, info in functions.items() for f in info["planted"] if f["outcome"] == "missed"]
        if missed:
            missed.sort(key=lambda item: -(item[1]["change"] if item[1]["change"] is not None else 1e9))
            out += ["", "| Where | Mistake nobody noticed | Result changed by |", "|---|---|---|"]
            for key, fault in missed[:ROWS]:
                out.append(f"| {_name(key, package)} line {fault['line']} | `{_cell(fault['before'])}` became `{_cell(fault['after'])}` | {percent(fault['change'])} |")
            out += _more(len(missed))

    repeats = data["tests_that_repeat_the_formula"]
    if repeats:
        out += ["", "## Tests that compute the expected value with the code's own formula", ""]
        out.append("If the formula is wrong, these tests are wrong in the same way. Take the expected value from a paper, a standard or a worked example.")
        out += ["", "| Test | Function |", "|---|---|"]
        rows = [(test, function) for test, found in sorted(repeats.items()) for function in found]
        out += [f"| `{_cell(test)}` | {_name(function, package)} |" for test, function in rows[:ROWS]]
        if len(rows) > ROWS:
            out.append(f"| ... and {len(rows) - ROWS} more in the JSON file | |")

    notes = []
    if data["no_test_runs"]:
        notes.append(f"No test runs {len(data['no_test_runs'])} functions: {_list(data['no_test_runs'], package)}.")
    if data["out_of_time"]:
        notes.append(f"The time limit was reached before {len(data['out_of_time'])} functions: {_list(data['out_of_time'], package)}.")
    if data["compiled_not_checked"]:
        notes.append(f"{len(data['compiled_not_checked'])} functions are compiled with numba or similar and were not checked.")
    if data["result_could_not_be_changed"]:
        notes.append(f"Results that howwrong could not multiply, so nothing is known about them: {_list(data['result_could_not_be_changed'], package)}.")
    if data["test_files_not_loaded"]:
        files = data["test_files_not_loaded"]
        notes.append(f"{len(files)} test files could not be loaded: {', '.join(f'`{f}`' for f in files[:5])}.")
    if data["test_files_not_run"]:
        files = data["test_files_not_run"]
        notes.append(f"{len(files)} files look like tests, but pytest did not run any test in them: {', '.join(f'`{f}`' for f in files[:5])}.")
    if data["tests_failing_before_any_change"]:
        notes.append(f"{len(data['tests_failing_before_any_change'])} tests fail on the code as it is and were left out. Either the test or the code is wrong. Check the expected value against its source before you change the test.")
    if data["tests_not_repeatable"]:
        notes.append(f"{len(data['tests_not_repeatable'])} tests do not give the same answer twice and were ignored.")
    if notes:
        out += ["", "## Not checked", ""] + [f"- {note}" for note in notes]
    out += [
        "",
        "<sub>howwrong changes one result or one formula at a time, in memory, and runs the project's own tests. "
        "It shows what the tests would miss. It does not show that the code is right.</sub>",
        "",
    ]
    return "\n".join(out)
