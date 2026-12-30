"""howwrong check | brief | compare"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from . import __version__, docs, report
from .faults import find_function
from .repeats import code_formulas, named_numbers, repeated_formulas
from .runner import Bench, Check
from .source import Package, locate, scan


def _seconds(text: str) -> float:
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([smh]?)", text.strip())
    if not match:
        raise argparse.ArgumentTypeError(f"{text!r} is not a time, use 90s, 10m or 1h")
    return float(match[1]) * {"": 1, "s": 1, "m": 60, "h": 3600}[match[2]]


def _share(text: str) -> float:
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*%", text.strip())
    if not match:
        raise argparse.ArgumentTypeError(f"{text!r} is not a percentage, use for example 10%")
    return float(match[1]) / 100


def _say(text: str) -> None:
    print(f"howwrong: {text}", file=sys.stderr, flush=True)


def changed_functions(package: Package, reference: str) -> list[str]:
    """Functions whose lines differ from another git revision."""
    path = package.path if package.path.is_dir() else package.path.parent

    def git(*arguments: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", *arguments], cwd=path, capture_output=True, text=True)

    top = git("rev-parse", "--show-toplevel")
    fork = git("merge-base", reference, "HEAD")  # changes made on the other branch since then are not ours
    start = fork.stdout.strip() or reference
    diff = git("diff", "--unified=0", "--no-color", "--no-ext-diff", start, "--", str(package.path))
    if top.returncode or diff.returncode:
        raise SystemExit(f"howwrong: cannot compare with {reference!r}: {(top.stderr + diff.stderr).strip()}")
    lines: dict[str, set[int]] = {}
    current = None
    for line in diff.stdout.splitlines():
        if line.startswith("+++ "):
            name = line[4:].split("\t")[0]
            current = None if name == "/dev/null" else str((Path(top.stdout.strip()) / name.removeprefix("b/")).resolve())
        elif current and (match := re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)):
            first, count = int(match[1]), int(match[2] or 1)
            lines.setdefault(current, set()).update(range(first, first + max(count, 1)))
    return [
        key for key, f in package.functions.items() if lines.get(str(Path(f.file).resolve()), set()) & set(range(f.line, f.end_line + 1))
    ]


def _find_key(package: Package, name: str) -> str:
    plain = name.replace(":", ".")
    matches = [k for k in package.functions if k.replace(":", ".") == plain] or [
        k for k in package.functions if k.replace(":", ".").endswith("." + plain)
    ]
    if len(matches) != 1:
        hint = f"it matches {', '.join(sorted(matches)[:8])}" if matches else "no such function"
        raise SystemExit(f"howwrong: {name!r}: {hint}")
    return matches[0]


def _find_keys(package: Package, name: str) -> list[str]:
    """Every function of a module or subpackage, or else the one function with this name."""
    plain = name.replace(":", ".")
    return [k for k, f in package.functions.items() if f"{f.module}.".startswith(f"{plain}.")] or [_find_key(package, name)]


def _repeats(check: Check) -> dict[str, dict[str, list[str]]]:
    known = check.package.functions
    names = {key: known[key].name for key in check.functions}  # the name by which a test uses the function
    for key in known if check.wanted is None else check.wanted:
        info = known[key]
        if "." in info.qualname and not info.returns and not info.compiled:  # its result stays in the object, so a test names only the class
            names.setdefault(key, info.qualname.split(".")[-2])
    trees: dict[str, ast.Module] = {}
    numbers: dict[str, dict[str, ast.expr]] = {}
    code: dict[str, ast.FunctionDef] = {}
    for key in names:
        info = known[key]
        if info.file not in trees:
            trees[info.file] = ast.parse(Path(info.file).read_text(encoding="utf-8"))
            numbers[info.file] = named_numbers(trees[info.file])
        code[key] = find_function(trees[info.file], info.qualname)
    wanted = code_formulas(code, {key: numbers[known[key].file] for key in code})
    by_name = {key: pair for key, pair in wanted.items() if key in check.functions}
    by_class = {key: pair for key, pair in wanted.items() if key not in check.functions}
    found: dict[str, dict[str, dict[str, list[str]]]] = {}
    result: dict[str, dict[str, list[str]]] = {}
    for nodeid, info in check.tests.items():
        if info["outcome"] != "passed":
            continue
        file = info["file"]
        if file not in found:
            found[file] = {}
            try:
                source = Path(file).read_text(encoding="utf-8")
                for formulas, min_size in ((by_name, 2), (by_class, 4)):  # a class has many formulas, so a short one says little
                    for test, shared in repeated_formulas(source, formulas, names, min_size).items():
                        found[file].setdefault(test, {}).update(shared)
            except (SyntaxError, UnicodeDecodeError, OSError):
                pass
        plain = nodeid.split("[")[0]
        for key, shared in found[file].get(plain.split("::")[-1], {}).items():
            if key not in check.functions or nodeid in check.functions[key].tests:
                result.setdefault(plain, {})[key] = shared[:3]
    return result


def _write(path: str | None, text: str, add: bool = False) -> None:
    if path:
        with open(path, "a" if add else "w", encoding="utf-8") as file:
            file.write(text)


def _check(args: argparse.Namespace) -> int:
    started = time.monotonic()
    package = scan(locate(args.package))
    keys = None
    if args.changed_since:
        keys = changed_functions(package, args.changed_since)
        if not keys:
            text = f"# How wrong could the results be before a test notices?\n\nNo function of `{package.name}` changed since `{args.changed_since}`.\n"
            print(text)
            _write(args.report, text)
            _write(args.summary, text, add=True)
            return 0
    if args.only:
        keys = list(dict.fromkeys(key for name in args.only for key in _find_keys(package, name)))
    with Bench(package, args.tests, args.pytest_args, args.jobs, started + args.budget) as bench:
        check = Check(bench, keys, args.mistakes, args.seed, _say).go()
        data = report.summary(check, _repeats(check))
    text = report.markdown(data)
    print(text)
    _write(args.report, text)
    _write(args.summary, text, add=True)
    _write(args.json, json.dumps(data, indent=1) + "\n")
    if args.fail_over is not None:
        worst = [k for k, f in data["functions"].items() if (f["largest_error_missed"] or 0) >= args.fail_over]
        if worst:
            _say(f"{len(worst)} functions could be wrong by {args.fail_over:.3g} times their value or more without a failing test.")
            return 1
    return 0


def _brief(args: argparse.Namespace) -> int:
    package = scan(locate(args.function.split(":")[0].split(".")[0] if not args.package else args.package))
    print(docs.brief(package, _find_key(package, args.function)))
    return 0


def _compare(args: argparse.Namespace) -> int:
    package = scan(locate(args.package))
    watch = [k for k, f in package.functions.items() if f.returns and not f.compiled and not f.is_generator]
    with Bench(package, args.tests, args.pytest_args) as bench:
        run = bench.run({"watch": watch, "keep": 0}, stop=False)
    if run["status"] != "done" or not run["tests"]:
        raise SystemExit("howwrong: the tests could not be run.\n" + "\n".join(run["output"].strip().splitlines()[-25:]))
    rows = docs.compare(package, run, args.ask_at)
    text = docs.markdown(rows, package.name, args.ask_at)
    print(text)
    _write(args.report, text)
    _write(args.json, json.dumps(rows, indent=1) + "\n")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="howwrong", description="How wrong could your results be before a test notices?")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser("check", help="make results slightly wrong and see which tests notice")
    check.add_argument("package", help="import name or path of the package, for example mypackage or src/mypackage")
    check.add_argument("--tests", nargs="+", default=["tests"], help="what to give to pytest (default: tests)")
    check.add_argument("--budget", type=_seconds, default=600.0, metavar="TIME", help="stop starting new runs after this time (default: 10m)")
    check.add_argument("--jobs", type=int, default=max(1, os.cpu_count() or 1), help="test runs at the same time (default: number of processors)")
    check.add_argument("--mistakes", type=int, default=3, help="mistakes to plant in each function (default: 3)")
    check.add_argument("--seed", type=int, default=0, help="another number plants other mistakes")
    check.add_argument("--changed-since", metavar="REF", help="only functions that differ from this git revision")
    check.add_argument("--only", nargs="+", metavar="NAME", help="only these functions, modules or subpackages")
    check.add_argument("--fail-over", type=_share, metavar="SIZE", help="exit with 1 if an error of this size goes unnoticed, for example 10%%")
    check.add_argument("--summary", help=argparse.SUPPRESS)
    check.set_defaults(run=_check)

    brief = commands.add_parser("brief", help="print what a function promises, without its code")
    brief.add_argument("function", help="for example mypackage.module.function")
    brief.add_argument("--package", help="path of the package if it is not installed")
    brief.set_defaults(run=_brief)

    compare = commands.add_parser("compare", help="run tests written from the documentation and show where the code disagrees")
    compare.add_argument("package")
    compare.add_argument("--tests", nargs="+", required=True)
    compare.add_argument("--ask-at", type=_share, default=docs.ASK_AT, metavar="SHARE", help="share of failing tests that asks for a person (default: 25%%)")
    compare.set_defaults(run=_compare)

    for command in (check, compare):
        command.add_argument("--report", metavar="FILE", help="also write the page to a Markdown file")
        command.add_argument("--json", metavar="FILE", help="write every detail to a JSON file")
        command.add_argument("--pytest-args", nargs=argparse.REMAINDER, default=[], help="everything after this goes to pytest")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    raise SystemExit(main())
