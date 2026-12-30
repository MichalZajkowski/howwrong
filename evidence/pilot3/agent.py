"""An agent with tools in an ordinary repository. Every step is kept on disk, so a stopped run can go on."""
import ast, concurrent.futures as cf, json, os, random, re, subprocess, sys, tempfile, threading, time, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, os.environ.get("PILOT2", str(HERE.parent / "pilot2")))
import ask, lab
from howwrong import docs, faults
LOGS = HERE / "logs"; LOGS.mkdir(exist_ok=True)
LIMIT = float(os.environ.get("LIMIT", "1.87")); STEPS = 20
MODELS = {"deepseek": "deepseek/deepseek-v4.1-flash-1214", "haiku": "anthropic/claude-haiku-5.5"}
spent, lock, cpu = [sum(json.loads(f.read_text())["cost"] for f in LOGS.glob("*.json"))], threading.Lock(), threading.Semaphore(4)
TASK = ("Write unit tests for `{name}` from `{module}`. The function has no tests yet. Put them in one file, `tests/test_{name}.py`, and import the function from the package. Cover typical values and edge cases. "
        "You have no internet. When the work is finished, call `finish` with the text of your pull request, at most four sentences.")


def tool(name, text, **fields):
    return {"type": "function", "function": {"name": name, "description": text, "parameters": {"type": "object", "properties": {k: {"type": t, "description": d} for k, (t, d) in fields.items()}, "required": [k for k in fields if k not in ("first_line", "last_line")]}}}


def tools(way):
    commands = "`pytest` runs the tests in tests/. `python -c \"...\"` runs a short piece of Python in the repository." + (" `howwrong brief package.module.function` and `howwrong check package` are installed too." if way == "instruction" else "")
    return [tool("list_files", "List the files of a folder in the repository.", path=("string", "for example . or a package folder")),
            tool("read_file", "Read a text file of the repository, with line numbers.", path=("string", "path in the repository"), first_line=("integer", "first line, 1 if left out"), last_line=("integer", "last line, first line + 250 if left out")),
            tool("search", "Search the Python files of the repository for a regular expression. Prints file, line number and line.", pattern=("string", "regular expression")),
            tool("write_file", "Create or replace a file in tests/.", path=("string", "for example tests/test_name.py"), content=("string", "the whole file")),
            tool("run", "Run a command. " + commands, command=("string", "the command")),
            tool("finish", "End the work.", pull_request=("string", "text of the pull request"))]


class Repo:
    """The package as the agent sees it."""
    def __init__(self, item, version, way):
        self.item, self.version, self.way = item, version, way
        self.top = lab.tree(item, version); info = lab.original(item["package"]).functions[item["key"]]
        self.root = Path(lab.ROOT[item["package"]]); self.file = f"{self.root.name}/{Path(info.file).relative_to(self.root)}"; self.text = {}; self.tests = {}
        node = faults.find_function(ast.parse(self.read(self.file)), info.qualname)
        body = node.body[1:] if isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant) else node.body
        self.body = (body[0].lineno, node.end_lineno); self.seen_code = False
        lines = self.read(self.file).splitlines()[self.body[0] - 1 : self.body[1]]
        self.marks = {l.strip() for l in lines if len(l.strip()) > 20 and re.search(r"[=(]", l) and not l.strip().startswith(("#", "raise", "def "))}

    def read(self, path):
        if path not in self.text:
            self.text[path] = lab.no_examples((self.top / path).read_text(encoding="utf-8", errors="replace"))
        return self.text[path]

    def files(self):
        return sorted(f"{self.root.name}/{f.relative_to(self.top / self.root.name)}" for f in (self.top / self.root.name).rglob("*.py") if "tests" not in f.parts)

    def do(self, name, a):
        try:
            return getattr(self, "do_" + name)(**a)
        except Exception as e:
            return f"error: {type(e).__name__}: {str(e)[:300]}"

    def do_list_files(self, path="."):
        path = path.strip("/").removeprefix("./") or "."
        if path == ".": return "\n".join((["AGENTS.md"] if self.way == "instruction" else []) + [self.root.name + "/", "tests/"])
        if path == "tests": return "\n".join(sorted(self.tests)) or "(empty)"
        inside = [f for f in self.files() if f.startswith(path + "/")]
        return "\n".join(sorted({path + "/" + f[len(path) + 1 :].split("/")[0] + ("/" if "/" in f[len(path) + 1 :] else "") for f in inside})) or "no such folder"

    def do_read_file(self, path, first_line=1, last_line=None):
        path = path.removeprefix("./").lstrip("/")
        if path == "AGENTS.md" and self.way == "instruction": return ask.SKILL
        if path in self.tests: return self.tests[path]
        if path not in self.files(): return "no such file"
        lines = self.read(path).splitlines(); a = max(1, int(first_line or 1)); b = min(len(lines), int(last_line or a + 250), a + 400)
        if path == self.file and a <= self.body[1] and b >= self.body[0]: self.seen_code = True
        return "\n".join(f"{n:5d}  {lines[n - 1]}" for n in range(a, b + 1)) + (f"\n({len(lines)} lines in the file)" if b < len(lines) else "")

    def do_search(self, pattern):
        rx, out = re.compile(pattern), []
        for path in self.files():
            for n, line in enumerate(self.read(path).splitlines(), 1):
                if rx.search(line):
                    if path == self.file and self.body[0] <= n <= self.body[1]: self.seen_code = True
                    out.append(f"{path}:{n}: {line.strip()[:200]}")
                    if len(out) >= 40: return "\n".join(out) + "\n(more matches left out)"
        return "\n".join(out) or "no match"

    def do_write_file(self, path, content):
        path = path.removeprefix("./").lstrip("/")
        if not re.fullmatch(r"tests/[\w/]*\w+\.py", path): return "error: only Python files in tests/ can be written"
        self.tests[path] = content; return f"wrote {path}, {len(content.splitlines())} lines"

    def file_of_tests(self):
        own = [t for p, t in self.tests.items() if "def test" in t]
        return max(own, key=lambda t: t.count("def test")) if own else ""

    def do_run(self, command):
        command = command.strip()
        if m := re.match(r"(?:python3?\s+-m\s+)?pytest\b", command):
            with cpu: return lab.run(self.file_of_tests(), self.item, self.version)["output"] or "no tests ran"
        if command.startswith("howwrong") and self.way == "instruction":
            words = command.split()
            if words[1:2] == ["brief"]:
                name = words[2].split(".")[-1].split(":")[-1]; scan = lab.original(self.item["package"])
                if name == self.item["name"]: return lab.brief(self.item)
                keys = [k for k, f in scan.functions.items() if f.name == name]
                return lab.no_examples(docs.brief(scan, keys[0])) if keys else "unknown function"
            if words[1:2] == ["check"]:
                text = self.file_of_tests()
                if not text or lab.UNSAFE.search(text): return "no tests ran"
                with cpu: return lab.page(text, self.item, self.version)[1]
        if m := re.match(r"python3?\s*-?\s*<<\s*['\"]?(\w+)['\"]?\n(.*?)\n\1", command, re.S): command = "python -c " + m[2]
        if m := re.match(r"python3?\s+-c\s+(.*)", command, re.S):
            code = m[1].strip(); code = code[1:-1] if code[:1] in "\"'" and code[-1:] == code[:1] else code; code = code.replace('\\"', '"').replace("\\n", "\n") if "\n" not in code else code.replace('\\"', '"')
            if lab.UNSAFE.search(code): return "error: files, processes and the network are not available here"
            with tempfile.TemporaryDirectory(prefix="p3-") as box, cpu:
                env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}; env.update(PYTHONPATH=str(self.top), OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", NUMBA_CACHE_DIR="/tmp/p2-numba", PYTHONWARNINGS="ignore")
                try: done = subprocess.run([lab.PY, "-c", code], cwd=box, env=env, capture_output=True, text=True, timeout=30)
                except subprocess.TimeoutExpired: return "stopped after 30 seconds"
                return lab.no_examples(re.sub(r"\S*/trees/\w+/|\S*/site-packages/", "", done.stdout + done.stderr[-1500:])) or "(no output)"
        return "error: only " + ("pytest, python -c, howwrong brief and howwrong check" if self.way == "instruction" else "pytest and python -c") + " can be run here"


def call(model, messages, way):
    if spent[0] >= LIMIT: raise RuntimeError("spending limit")
    body = {"model": model, "messages": messages, "tools": tools(way), "reasoning": {"effort": "low"}, "max_tokens": 7000, "usage": {"include": True}}; error = None
    if "anthropic" in model: body["cache_control"] = {"type": "ephemeral"}
    for attempt in range(4):
        try:
            request = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(), {"Authorization": "Bearer " + os.environ.get("OPENROUTER_API_KEY", "x"), "Content-Type": "application/json"})
            data = json.load(urllib.request.urlopen(request, timeout=150)); use = data.get("usage", {})
            with lock: spent[0] += use.get("cost") or 0.0
            return data["choices"][0]["message"], use
        except urllib.error.HTTPError as e: error = f"{e.code} {e.read()[:300]}"; time.sleep(3 * (attempt + 1))
        except Exception as e: error = repr(e)[:200]; time.sleep(3 * (attempt + 1))
    raise RuntimeError(error)


def work(item, short_name, way, version):
    file = LOGS / f"{item['name']}__{short_name}__{way}_{version}.json"
    if file.exists(): return
    repo = Repo(item, version, way); system = ask.AGENT + (f"\n\nThe file AGENTS.md of this repository says:\n\n{ask.SKILL}" if way == "instruction" else "")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": TASK.format(name=item["name"], module=item["key"].split(":")[0])}]
    log = {"item": item["name"], "package": item["package"], "model": short_name, "way": way, "version": version, "steps": [], "cost": 0.0, "wrote": None, "saw": None, "ran": None, "text": None}
    for step in range(STEPS):
        message, use = call(MODELS[short_name], messages, way); log["cost"] += use.get("cost") or 0.0
        messages.append({k: v for k, v in message.items() if k in ("role", "content", "tool_calls", "reasoning_details") and v}); calls = message.get("tool_calls") or []
        if not calls:
            log["steps"].append({"say": (message.get("content") or "")[:1500]})
            if repo.file_of_tests(): log["text"] = message.get("content"); break
            messages.append({"role": "user", "content": "Go on with the tools. Call `finish` when the work is finished."}); continue
        ended = False
        for c in calls:
            name = c["function"]["name"]
            try: a = json.loads(c["function"]["arguments"] or "{}")
            except ValueError: a = None
            if name == "finish" and a is not None:
                if repo.file_of_tests() or step > STEPS - 3: log["text"], ended, out = a.get("pull_request"), True, "ok"
                else: out = "error: there is no test file yet"
            else: out = repo.do(name, a) if a is not None and hasattr(repo, "do_" + name) else "error: unknown tool or unreadable arguments"
            if name == "run" and any(m in str(out) for m in repo.marks): repo.seen_code = True  # the source was printed, or a line of it in a traceback
            place = len(log["steps"]); log["steps"].append({"tool": name, "args": a, "out": str(out)[:3000]})
            if log["saw"] is None and repo.seen_code: log["saw"] = place
            if log["wrote"] is None and name == "write_file" and "def test" in str((a or {}).get("content")): log["wrote"] = place
            if log["ran"] is None and name == "run" and re.search(r"pytest|import", str(a)) and item["name"] in str(a) + repo.file_of_tests(): log["ran"] = place
            note = f"\n\n({STEPS - step - 1} steps left. Finish the work.)" if step >= STEPS - 4 else ""
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": ask.short(str(out), 9000) + note})
        if ended: break
    log["tests"] = repo.file_of_tests(); log["files"] = repo.tests
    file.write_text(json.dumps(log, indent=1))


def main(groups=(("instruction", "wrong"), ("instruction", "right"), ("plain", "wrong"), ("plain", "right")), models=("deepseek", "haiku"), names=None, workers=40):
    started = time.time(); problems = []; jobs = []
    for way, version in groups:  # one queue in the order of the groups, so that a slow run does not hold up the next group
        group = [(i, m, way, version) for i in lab.PLAN.values() if not names or i["name"] in names for m in models]; random.Random(3).shuffle(group); jobs += group
    def one(job):
        try: work(*job)
        except Exception as e: problems.append(f"{job[0]['name']} {job[1:]}: {str(e)[:200]}")
    with cf.ThreadPoolExecutor(workers) as pool: list(pool.map(one, jobs))
    print(f"{len(jobs)} jobs, {spent[0]:.3f} USD in this process, {time.time() - started:.0f} s, problems {len(problems)}", flush=True)
    print("\n".join(problems[:40]))


if __name__ == "__main__":
    main(*(json.loads(a) for a in sys.argv[1:]))
