"""Tests written from the documentation: hand over the description without the code, then compare."""
from __future__ import annotations

import ast
from pathlib import Path

from .faults import find_function
from .repeats import mentioned_functions
from .source import Package

ASK_AT = 0.25


def brief(package: Package, key: str) -> str:
    """What a function promises: its signature and its description. The code is left out on purpose."""
    info = package.functions[key]
    tree = ast.parse(Path(info.file).read_text(encoding="utf-8"))
    func = find_function(tree, info.qualname)
    text = ast.get_docstring(func)
    owner = ""
    if "." in info.qualname:
        name = info.qualname.split(".")[0]
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name == name and ast.get_docstring(node):
                owner = f"Description of the class {name}:\n\n{ast.get_docstring(node)}\n\n"
    shell = ast.FunctionDef(func.name, func.args, [ast.Expr(ast.Constant(...))], [], func.returns, None)
    shell = ast.fix_missing_locations(ast.copy_location(shell, func))
    if hasattr(func, "type_params"):
        shell.type_params = func.type_params
    signature = ast.unparse(shell).rsplit(":", 1)[0]
    lines = [f"# {info.module}.{info.qualname}", "", f"{signature}: ...", ""]
    if owner:
        lines.append(owner)
    if text:
        lines += ["Description:", "", text]
    else:
        lines += [
            "There is no description. A test written now can only copy what the code does.",
            "Write down first what the function should return: inputs with units, the formula with its source,",
            "one worked example from outside the code, and where the formula stops being valid.",
        ]
    lines += ["", "The code is left out on purpose. Take expected values from this description, a paper, a standard or a worked example."]
    return "\n".join(lines) + "\n"


def compare(package: Package, run: dict, ask_at: float = ASK_AT) -> list[dict]:
    """For every function: how many tests written from its description disagree with the code."""
    names: dict[str, list[str]] = {}
    for key, info in package.functions.items():
        names.setdefault(info.name, []).append(key)
    links: dict[str, dict[str, set[str]]] = {}
    problems = {f["test"]: f"{f['type']}: {f['message'].splitlines()[0] if f['message'] else ''}"[:200] for f in reversed(run["failures"])}
    rows: dict[str, dict] = {}
    for nodeid, info in run["tests"].items():
        file = info["file"]
        if file not in links:
            links[file] = mentioned_functions(Path(file).read_text(encoding="utf-8"), set(names))
        test_name = nodeid.split("::")[-1].split("[")[0]
        for name in links[file].get(test_name, ()):
            called = [k for k in names[name] if f"test:{nodeid}" in run["calls"].get(k, {})] or names[name][:1]
            for key in called:
                row = rows.setdefault(key, {"function": key, "agree": 0, "disagree": 0, "problems": []})
                if info["outcome"] == "failed":
                    row["disagree"] += 1
                    row["problems"].append({"test": nodeid, "message": problems.get(nodeid, "")})
                elif info["outcome"] == "passed":
                    row["agree"] += 1
    for row in rows.values():
        total = row["agree"] + row["disagree"]
        row["share"] = row["disagree"] / total if total else 0.0
        row["look_at_the_code"] = bool(total) and row["share"] >= ask_at
    return sorted(rows.values(), key=lambda r: (-r["share"], r["function"]))


def markdown(rows: list[dict], package: str, ask_at: float = ASK_AT) -> str:
    asked = [r for r in rows if r["look_at_the_code"]]
    out = ["# Do the code and its documentation agree?", ""]
    out.append(f"**{len(asked)} of {len(rows)} functions need a person to compare the code with its source.**")
    out += ["", "| Function | Tests from the description | Disagree with the code | What to do |", "|---|---|---|---|"]
    for row in rows:
        total = row["agree"] + row["disagree"]
        if row["look_at_the_code"]:
            advice = "**Check the code against the source**"
        elif row["disagree"]:
            advice = "Probably the test, check it"
        else:
            advice = "Agrees"
        out.append(f"| `{row['function'].split(':', 1)[1]}` | {total} | {row['disagree']} ({row['share']:.0%}) | {advice} |")
    details = [(r, p) for r in rows for p in r["problems"]]
    if details:
        out += ["", "## Disagreements", ""]
        out += [f"- `{p['test'].split('::')[-1]}`: {p['message']}" for _, p in details[:20]]
        if len(details) > 20:
            out.append(f"- ... and {len(details) - 20} more")
    out += [
        "",
        f"<sub>A function is flagged when at least {ask_at:.0%} of the tests written from its description fail. "
        "A disagreement can be a mistake in the code, in the description or in the test. Do not change the expected value to match the code before you know which.</sub>",
        "",
    ]
    return "\n".join(out)
