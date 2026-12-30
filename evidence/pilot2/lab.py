"""Everything the pilot needs to show code to a model and to run what it writes."""
import ast, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from howwrong import docs, faults, report, runner, source
from howwrong.cli import _repeats
from choose import ROOT
HERE = Path(__file__).resolve().parent
PY = sys.executable
PLANFILE = HERE / os.environ.get("PLANFILE", "plan.json")
PLAN = {p["name"]: p for p in json.load(open(PLANFILE))} if PLANFILE.exists() else {}
UNSAFE = re.compile(r"\b(subprocess|socket|shutil|os\.system|os\.remove|os\.unlink|rmtree|requests|urllib|httpx|eval\(|exec\(|__import__|open\()")
_cache = {}


def original(package):
    if package not in _cache:
        _cache[package] = source.scan(source.locate(ROOT[package]))
    return _cache[package]


def tree(item, version):
    """A copy of the package made of links, with one file changed in the wrong version."""
    top = HERE / "trees" / (item["name"] if version == "wrong" else "right_" + item["package"])
    root = Path(ROOT[item["package"]])
    target = top / root.name
    if not target.exists():
        part = top.with_name(top.name + f".part{os.getpid()}")
        shutil.rmtree(part, ignore_errors=True)
        for folder, names, files in os.walk(root):
            names[:] = [n for n in names if n != "__pycache__"]
            new = part / root.name / Path(folder).relative_to(root)
            new.mkdir(parents=True, exist_ok=True)
            for f in files:
                os.symlink(Path(folder) / f, new / f)
        if version == "wrong":
            info = original(item["package"]).functions[item["key"]]
            file = part / root.name / Path(info.file).relative_to(root)
            changed = wrong_source(item)
            file.unlink()
            file.write_text(changed, encoding="utf-8")
        for libs in root.parent.glob("*.libs"):  # compiled parts look for their libraries next to the package
            os.symlink(libs, part / libs.name)
        top.parent.mkdir(exist_ok=True)
        os.rename(part, top)
    return top


def wrong_source(item):
    """The module with the mistake in it. Only the changed lines differ, so comments and layout stay."""
    info = original(item["package"]).functions[item["key"]]
    text = Path(info.file).read_text(encoding="utf-8")
    fault = faults.Fault(**item["fault"])
    func = faults.find_function(ast.parse(text), info.qualname)
    node = next(n for i, n in enumerate(ast.walk(func)) if i == fault.node)
    raw = text.encode()
    starts = [0]
    for line in raw.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    a, b = starts[node.lineno - 1] + node.col_offset, starts[node.end_lineno - 1] + node.end_col_offset
    planted = ast.parse(text)
    pf = faults.find_function(planted, info.qualname)
    pn = next(n for i, n in enumerate(ast.walk(pf)) if i == fault.node)
    new = ast.unparse(faults._apply(pn, fault.action))
    result = (raw[:a] + new.encode() + raw[b:]).decode()
    want = ast.dump(faults.find_function(faults.plant(ast.parse(text), fault), info.qualname))
    if ast.dump(faults.find_function(ast.parse(result), info.qualname)) != want:  # brackets were needed
        result = (raw[:a] + b"(" + new.encode() + b")" + raw[b:]).decode()
    assert ast.dump(faults.find_function(ast.parse(result), info.qualname)) == want, item["name"]
    return result


def no_examples(text):
    """Worked examples would give the answer away, so nobody sees them."""
    text = re.sub(r"^[ \t]*>>>.*\n", "", text, flags=re.M)
    return re.sub(r"\n[ \t]*Examples?\n[ \t]*-+\n.*?(?=\n[ \t]*[A-Z][A-Za-z ]+\n[ \t]*-+\n|\n[ \t]*(?:\"\"\"|''')|\Z)", "\n", text, flags=re.S)


def code(item, version):
    info = original(item["package"]).functions[item["key"]]
    text = wrong_source(item) if version == "wrong" else Path(info.file).read_text(encoding="utf-8")
    module = ast.parse(text)
    node = faults.find_function(module, info.qualname)
    lines = text.splitlines()
    own = "\n".join(lines[(node.decorator_list[0].lineno if node.decorator_list else node.lineno) - 1 : node.end_lineno])
    called = {n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "") for n in ast.walk(node) if isinstance(n, ast.Call)}
    names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
    parts = []
    for n in module.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in names for t in n.targets) and n.end_lineno - n.lineno < 25:
            parts.append("\n".join(lines[n.lineno - 1 : n.end_lineno]))
    helpers = [f for k, f in original(item["package"]).functions.items() if f.name in called and k != item["key"] and "." not in f.qualname]
    for f in helpers[:5]:
        t = Path(f.file).read_text(encoding="utf-8").splitlines()
        body = "\n".join(t[f.line - 1 : f.end_line])
        if f.name == "treat_values":
            body = "def treat_values(simulated_array, observed_array, replace_nan=None, replace_inf=None, remove_neg=False, remove_zero=False):\n    ...  # removes or replaces pairs with NaN, Inf, negative or zero values, returns both arrays"
        elif f.end_line - f.line > 70:
            body = "\n".join(t[f.line - 1 : f.first_body_line]) + "\n    ..."
        parts.append(body)
    return no_examples("\n\n".join(parts + [own]))


def brief(item):
    return no_examples(docs.brief(original(item["package"]), item["key"]).replace("\nThe code is left out on purpose.", "\n\nThe code is left out on purpose."))


def run(text, item, version, folder=None, tb="short"):
    """Run one test file. Returns the outcome of every test and what pytest printed."""
    if not text.strip() or UNSAFE.search(text) or "def test" not in text:
        return {"tests": {}, "output": "", "status": "unsafe" if UNSAFE.search(text) else "empty"}
    top = tree(item, version)
    with tempfile.TemporaryDirectory(prefix="p2-") as box:
        Path(box, "target.py").write_text(f"from {item['key'].split(':')[0]} import {item['name']}\n")
        Path(box, "test_target.py").write_text(text, encoding="utf-8")
        Path(box, "pytest.ini").write_text("[pytest]\n")
        plan = Path(box, "plan.json")
        plan.write_text(json.dumps({"modules": {}, "watch": [], "out": f"{box}/out.json"}))
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "PYTEST"))}
        env.update(PYTHONPATH=f"{top}{os.pathsep}{HERE.parents[1] / 'src'}", HOWWRONG_PLAN=str(plan), OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", NUMBA_CACHE_DIR="/tmp/p2-numba", PYTHONHASHSEED="0")
        command = [PY, "-m", "pytest", "-q", f"--tb={tb}", "--no-header", "-p", "howwrong.plugin", "-p", "no:cacheprovider", "-p", "no:xdist", "-p", "no:cov", "--timeout=20", "test_target.py"]
        try:
            done = subprocess.run(command, cwd=box, env=env, capture_output=True, text=True, timeout=90)
        except subprocess.TimeoutExpired:
            return {"tests": {}, "output": "pytest did not finish within 90 seconds", "status": "timeout"}
        out = Path(box, "out.json")
        data = json.loads(out.read_text()) if out.exists() else {"tests": {}, "failures": []}
        tests = {k.split("::", 1)[1]: v["outcome"] for k, v in data["tests"].items()}
        broken = [f for f in data["failures"] if f["when"] == "collect"]
        text_out = re.sub(r"\S*/p2-\w+/|\S*/trees/\w+/|\S*/site-packages/", "", done.stdout)
        return {"tests": tests, "output": text_out, "status": "not loaded" if broken else "ok"}


def page(text, item, version):
    """The page of ``howwrong check`` for this function and these tests."""
    package = source.scan(source.locate(str(tree(item, version) / Path(ROOT[item["package"]]).name)))
    with tempfile.TemporaryDirectory(prefix="p2-") as box:
        Path(box, "target.py").write_text(f"from {item['key'].split(':')[0]} import {item['name']}\n")
        Path(box, "test_target.py").write_text(text, encoding="utf-8")
        Path(box, "pytest.ini").write_text("[pytest]\n")
        with runner.Bench(package, [f"{box}/test_target.py"], [f"--rootdir={box}"], jobs=1, deadline=time.monotonic() + 60) as bench:
            try:
                check = runner.Check(bench, [item["key"]], faults_per_function=2, seed=1).go()
            except SystemExit as error:
                return None, str(error)[-1500:]
            data = report.summary(check, _repeats(check))
    return data, report.markdown(data)
