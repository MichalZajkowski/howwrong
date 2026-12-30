"""Runs the check on merged pull requests of three projects, before and after each change. No AI model.

    git clone https://github.com/PyLops/pylops        (also pvlib/pvlib-python and pythermalcomfort/pythermalcomfort)
    python measure.py pulls                           writes pulls.json: merge commit, base and files of every pull request in ../pulls
    python measure.py changed pylops:895              writes changed.json: functions whose code changed, not only their comments
    python measure.py check pylops:895                before and after: the test files that name one of these functions
    python measure.py check --whole pylops:895        the whole test suite, for functions where 10% passed or no test arrived
    python measure.py newtests pylops:895             the tests of the pull request on the code before it

Run it in the folder with the clones, in an environment where howwrong, pytest and the three packages' dependencies are installed.
Results go to results/. pvlib ran without numba, because compiled functions cannot be made wrong from outside.
"""
import ast, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE, WORK = Path(__file__).resolve().parent, Path.cwd()
PACKAGE = {"pylops": "pylops", "pvlib-python": "pvlib", "pythermalcomfort": "pythermalcomfort"}
TESTS = {"pylops": "pytests", "pvlib-python": "tests", "pythermalcomfort": "tests"}
OFFLINE = {"pvlib-python": ["-m", "not remote_data"]}
OUT = WORK / "results"


def git(repo, *args): return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


def numbers():
    "The pull requests of these projects in the list of ../pulls/README.md"
    text = (HERE.parent / "pulls" / "README.md").read_text(encoding="utf-8")
    return {repo: re.findall(r"\d+", re.search(rf"^\*\*[\w-]+/{repo}:\*\*(.*)$", text, re.M)[1]) for repo in PACKAGE}


def pulls():
    out = []
    for repo, wanted in numbers().items():
        log = [l.split("\x1f") for l in git(WORK / repo, "log", "--all", "--since=2026-10-25", "--format=%H%x1f%cs%x1f%s%x1f%P").splitlines()]
        for n in wanted:
            sha, date, title, parents = ([l for l in log if re.match(rf"Merge (pull request|PR) #{n} ", l[2])] or [l for l in log if l[2].endswith(f"(#{n})")])[-1]
            base = parents.split()[0]; files = git(WORK / repo, "diff", "--name-only", base, sha).splitlines()
            out.append(dict(repo=repo, n=int(n), merged=date, title=title, sha=sha, base=base, release=bool(re.search(r"from (PyLops/dev|pythermalcomfort/development)$", title)),
                            tests=[f for f in files if f.endswith(".py") and re.match(r"(py)?tests/", f)]))
    (WORK / "pulls.json").write_text(json.dumps(out, indent=1)); print(len(out), "pull requests,", sum(r["release"] for r in out), "of them releases")


def tree(r, side):
    path = WORK / "trees" / f"{r['repo']}-{r['n']}-{side}"
    if not (path / ".git").exists(): git(WORK / r["repo"], "worktree", "add", "-f", "--detach", str(path), r["sha"] if side == "after" else r["base"])
    return path


def bodies(source):
    "Code of every function without its description"
    found = {}
    def visit(nodes, prefix):
        for n in nodes:
            if isinstance(n, ast.ClassDef): visit(n.body, f"{prefix}{n.name}.")
            elif isinstance(n, (ast.If, ast.Try)): visit([x for x in ast.walk(n) if isinstance(x, (ast.FunctionDef, ast.ClassDef))], prefix)
            elif isinstance(n, ast.FunctionDef): found[prefix + n.name] = ast.dump(ast.Module(n.body[1:] if ast.get_docstring(n) is not None else n.body, [])) + ast.dump(n.args)
    visit(ast.parse(source).body, ""); return found


def changed(r):
    from howwrong.cli import changed_functions, locate, scan
    path = tree(r, "after"); os.chdir(path); package = scan(locate(PACKAGE[r["repo"]])); out = []
    for key in changed_functions(package, r["base"]):
        f = package.functions[key]; file = Path(f.file).resolve().relative_to(path.resolve())
        old = subprocess.run(["git", "show", f"{r['base']}:{file}"], capture_output=True, text=True)
        a, b = bodies(old.stdout) if old.returncode == 0 else {}, bodies(Path(f.file).read_text(encoding="utf-8"))
        out.append(dict(key=key, kind="new" if f.qualname not in a else "code" if a[f.qualname] != b.get(f.qualname) else "text", returns=f.returns, compiled=f.compiled))
    return out


def near(path, r, keys):
    "Test files of the pull request and those that name one of the functions or its class"
    names = {part for k in keys for part in (k.split(":")[1].split(".")[-1], k.split(":")[1].split(".")[0]) if not part.startswith("__")}
    word = re.compile(r"\b(" + "|".join(map(re.escape, names)) + r")\b") if names else None
    found = {t for t in r["tests"] if (path / t).exists()}
    for f in (path / TESTS[r["repo"]]).rglob("test_*.py"):
        if word and word.search(f.read_text(encoding="utf-8", errors="replace")): found.add(str(f.relative_to(path)))
    return sorted(found) or [TESTS[r["repo"]]]


def check(r, functions, side, whole):
    name = f"{r['repo']}-{r['n']}-{side}"; keys = [f["key"] for f in functions if f["returns"] and (f["kind"] == "code" or (f["kind"] == "new" and side == "after"))]
    if whole: keys = [k for k in keys if k in json.loads((OUT / f"{name}.near.json").read_text())["weak"]]
    if not keys: return f"{name}: nothing to measure"
    path = tree(r, side); part = OUT / f"{name}.{'whole' if whole else 'near'}.json"
    cmd = [sys.executable, "-m", "howwrong", "check", PACKAGE[r["repo"]], "--only", *[k.replace(":", ".") for k in keys], "--tests", *([TESTS[r["repo"]]] if whole else near(path, r, keys)),
           "--budget", "30m", "--mistakes", "0", "--jobs", "1", "--json", str(part), "--report", str(part.with_suffix(".md"))]
    if r["repo"] in OFFLINE: cmd += ["--pytest-args", *OFFLINE[r["repo"]]]
    subprocess.run(cmd, cwd=path, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    d = json.loads(part.read_text()); compiled = {f["key"] for f in functions if f["compiled"]}
    d["weak"] = [k for k in keys if k not in compiled and (k not in d["functions"] or (d["functions"][k]["largest_error_missed"] or 0) >= 0.1)]
    part.write_text(json.dumps(d)); return f"{name}: " + "; ".join(f"{k.split(':')[1]} " + ("compiled" if k in compiled else "no test" if k not in d["functions"] else f"notices {d['functions'][k]['smallest_error_noticed']}, misses {d['functions'][k]['largest_error_missed']}") for k in keys)


def newtests(r):
    path = WORK / "trees" / f"{r['repo']}-{r['n']}-newtests"
    if not (path / ".git").exists(): git(WORK / r["repo"], "worktree", "add", "-f", "--detach", str(path), r["base"])
    git(path, "checkout", "-q", r["sha"], "--", *r["tests"])
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--no-header", "--tb=line", *OFFLINE.get(r["repo"], []), *r["tests"]], cwd=path, env=dict(os.environ, PYTHONPATH=str(path)), capture_output=True, text=True)
    return f"{r['repo']} {r['n']}: {p.stdout.strip().splitlines()[-1]} " + ", ".join(sorted({l.split(' ')[1].split('[')[0] for l in p.stdout.splitlines() if l.startswith('FAILED')}))


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or ["help"]; whole = "--whole" in rest; OUT.mkdir(exist_ok=True)
    if step == "pulls": pulls(); sys.exit()
    if step not in ("changed", "check", "newtests"): print(__doc__); sys.exit()
    all_ = {f"{r['repo']}:{r['n']}": r for r in json.loads((WORK / "pulls.json").read_text())}
    want = [a for a in rest if a != "--whole"] or [k for k, r in all_.items() if not r["release"]]
    table = json.loads((WORK / "changed.json").read_text()) if (WORK / "changed.json").exists() else {}
    if step == "changed":
        for k in want: table[k] = changed(all_[k]); print(k, ", ".join(f["key"].split(":")[1] for f in table[k] if f["kind"] != "text"), flush=True)
        (WORK / "changed.json").write_text(json.dumps(table, indent=1)); sys.exit()
    jobs = [(newtests, all_[k]) for k in want] if step == "newtests" else [(check, all_[k], table[k], side, whole) for k in want for side in ("before", "after")]
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(lambda j: j[0](*j[1:]), jobs): print(line, flush=True)
