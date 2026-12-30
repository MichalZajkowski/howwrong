"""The same two ways of working on mistakes that were really published and later fixed by the maintainers."""
import ast, json, sys
from pathlib import Path
import lab
from howwrong import docs, faults, source
B = str(lab.HERE / "bugs/{0}/{0}")  # get_bugs.py puts the source archives there
T, P = "pythermalcomfort", "pvlib"
CASES = [
    # package, function key, last version with the mistake, version with the fix, what was wrong
    (T, "models.utci:utci", "4.4.2", "4.4.3", "ln(1+T) instead of ln(T) in the vapour pressure"),
    (T, "models.cooling_effect:cooling_effect", "4.6.2", "4.7.0", "wrong factor when the result is given in Fahrenheit"),
    (T, "utilities:clo_dynamic_iso", "4.1.0", "4.2.0", "walking speed taken from another formula"),
    (T, "models.solar_gain:solar_gain", "4.6.2", "4.7.0", "wrong angle for a person lying down"),
    (T, "models.adaptive_en:adaptive_en", "4.6.2", "4.7.0", "valid up to 33.5 instead of 30 degrees"),
    (P, "pvsystem:sapm", "0.10.4", "0.10.5", "wrong temperature coefficient in one of the currents"),
]
PLAN = {}
for package, key, wrong, right, what in CASES:
    name = key.split(":")[1]
    PLAN[name] = {"package": package, "key": f"{package}.{key}", "name": name, "what": what, "dirs": {"wrong": B.format(f"{package}-{wrong}"), "right": B.format(f"{package}-{right}")}}
_scans = {}


def scan(item, version):
    where = f"{item['dirs'][version]}/{item['package']}"
    if where not in _scans:
        _scans[where] = source.scan(source.locate(where))
    return _scans[where]


def code(item, version):
    package = scan(item, version); info = package.functions[item["key"]]
    lines = Path(info.file).read_text(encoding="utf-8").splitlines()
    node = faults.find_function(ast.parse("\n".join(lines)), info.qualname)
    def used(node):
        return {n.func.attr for n in ast.walk(node) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)} | {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
    near = [f for f in package.functions.values() if "." not in f.qualname and f.key != item["key"] and f.end_line - f.line < 140]
    called = [f for f in near if f.name in used(node)]
    tree = ast.parse("\n".join(lines))
    module_names = {t.id: used(n.value) for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    second = set()
    for f in called:
        second |= used(faults.find_function(ast.parse(Path(f.file).read_text(encoding="utf-8")), f.qualname))
    for name in used(node) | second:
        second |= module_names.get(name, set())
    called += [f for f in near if f.name in second and f not in called and f.file == info.file]
    for f in list(called):  # one level deeper, so that no helper is only named
        third = used(faults.find_function(ast.parse(Path(f.file).read_text(encoding="utf-8")), f.qualname))
        called += [g for g in near if g.name in third and g not in called and g.file == info.file]
    parts = [(f.file, f.line, f.end_line) for f in called][:8]
    text = "\n\n".join("\n".join(Path(f).read_text(encoding="utf-8").splitlines()[a - 1 : b]) for f, a, b in parts)
    return lab.no_examples(text + "\n\n" + "\n".join(lines[(node.decorator_list[0].lineno if node.decorator_list else node.lineno) - 1 : node.end_lineno]))


def brief(item):
    return lab.no_examples(docs.brief(scan(item, "wrong"), item["key"]).replace("\nThe code is left out on purpose.", "\n\nThe code is left out on purpose."))


lab.PLAN, lab.code, lab.brief = PLAN, code, brief
lab.tree = lambda item, version: Path(item["dirs"][version])
lab.ROOT.update({T: f"/x/{T}", P: f"/x/{P}"})

if __name__ == "__main__":
    import os
    if sys.argv[1:] == ["look"]:
        for item in PLAN.values():
            a, b = code(item, "wrong"), code(item, "right")
            print(item["name"], len(a), len(b), "brief", len(brief(item)), "examples left:", ">>>" in a + brief(item), "Example" in brief(item))
        good = "from target import {n}\ndef test_it():\n    assert callable({n})\n"
        for item in PLAN.values():
            for v in ("wrong", "right"):
                r = lab.run(good.format(n=item["name"]), item, v); print(item["name"], v, r["status"], r["tests"], "" if r["status"] == "ok" else r["output"][-300:])
    else:
        import ask
        ask.main(models=["gpt", "haiku", "deepseek"])
