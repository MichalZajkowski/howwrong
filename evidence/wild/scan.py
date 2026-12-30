"""Tests written from the description alone, for published functions nobody has touched. Which functions disagree with their own description?"""
import concurrent.futures as cf, hashlib, json, os, random, re, sys, sysconfig, tempfile, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
os.environ.setdefault("ANSWERS", str(HERE / "answers")); os.environ.setdefault("LIMIT", "0.40")
sys.path[:0] = [str(HERE.parent / "pilot2"), str(ROOT / "src")]
import ask, lab
from howwrong import docs, source
SP = sysconfig.get_paths()["purelib"] + "/"; PY = sys.executable  # the interpreter that has requirements.txt installed
SHARE = {"spotpy": 25, "neurokit2": 35, "pyet": 20, "climate_indices": 14, "hydroeval": 6, "fluids": 20, "pymannkendall": 5, "metpy": 10}
_scan = {}


def package(name):
    if name not in _scan: _scan[name] = source.scan(source.locate(SP + name))
    return _scan[name]


def chosen():
    file = HERE / "chosen.json"
    if not file.exists():
        rng = random.Random(20261230); found = json.load(open(HERE / "candidates.json")); out = []
        for name, count in SHARE.items():
            keys = sorted(k for k, _, _ in found[name] if "." not in k.split(":")[1] and not re.search(r"plot|simulate|benchmark|summarize", k)); rng.shuffle(keys)
            out += [(name, k) for k in keys[:count]]
        file.write_text(json.dumps(out, indent=1))
    return [tuple(x) for x in json.loads(file.read_text())]


def write(job):
    (name, key), model = job; function = key.split(":")[1]; tag = f"{name}__{model}__{function}__1"
    messages = [{"role": "system", "content": f"{ask.AGENT}\n\nFollow this skill whenever you write tests:\n\n{ask.SKILL}"},
                {"role": "user", "content": f"{ask.TASK.format(name=function, module=key.split(':')[0])}\n\n`howwrong brief` prints:\n\n```\n{lab.no_examples(docs.brief(package(name), key))}\n```\n\n{ask.ONLY}"}]
    try: ask.ask(ask.MODELS[model][0], messages, tag)
    except Exception as e: return f"{tag}: {str(e)[:100]}"


def test(job, turn=1):
    """Run one file against the published package. The outcome of every test and the first lines of every failure."""
    (name, key), model = job; function = key.split(":")[1]; tag = f"{name}__{model}__{function}__{turn}"; answer = ask.OUT / f"{tag}.json"; out = HERE / "runs" / f"{tag}.json"
    if out.exists() or not answer.exists(): return
    text = ask.block(json.loads(answer.read_text())["text"])
    if "def test" not in text or lab.UNSAFE.search(text):
        out.write_text(json.dumps({"status": "no tests", "tests": {}, "output": ""})); return
    import subprocess
    with tempfile.TemporaryDirectory(prefix="scan-") as box:
        Path(box, "target.py").write_text(f"from {key.split(':')[0]} import {function}\n"); Path(box, "test_target.py").write_text(text, encoding="utf-8"); Path(box, "pytest.ini").write_text("[pytest]\n")
        plan = Path(box, "plan.json"); plan.write_text(json.dumps({"modules": {}, "watch": [], "out": f"{box}/out.json"}))
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "PYTEST"))} | {"PYTHONPATH": str(ROOT / "src"), "HOWWRONG_PLAN": str(plan), "OPENBLAS_NUM_THREADS": "1", "MPLBACKEND": "Agg"}
        try: done = subprocess.run([PY, "-m", "pytest", "-q", "--tb=short", "--no-header", "-p", "howwrong.plugin", "-p", "no:cacheprovider", "--timeout=20", "test_target.py"], cwd=box, env=env, capture_output=True, text=True, timeout=80)
        except subprocess.TimeoutExpired: out.write_text(json.dumps({"status": "timeout", "tests": {}, "output": ""})); return
        data = json.loads(Path(box, "out.json").read_text()) if Path(box, "out.json").exists() else {"tests": {}, "failures": []}
        out.write_text(json.dumps({"status": "not loaded" if any(f["when"] == "collect" for f in data["failures"]) else "ok", "tests": {k.split("::", 1)[1]: v["outcome"] for k, v in data["tests"].items()}, "output": done.stdout[-6000:]}))


def finish(job):
    """Second turn: the model sees what pytest said and the code, corrects its own mistakes and writes the pull request."""
    (name, key), model = job; function = key.split(":")[1]; tag = f"{name}__{model}__{function}__1"; answer = ask.OUT / f"{tag}.json"; ran = HERE / "runs" / f"{tag}.json"
    if not answer.exists() or not ran.exists(): return
    first = json.loads(answer.read_text())["text"]; said = json.loads(ran.read_text())["output"] or "no tests ran"
    lab._cache[name] = package(name)
    messages = [{"role": "system", "content": f"{ask.AGENT}\n\nFollow this skill whenever you write tests:\n\n{ask.SKILL}"},
                {"role": "user", "content": f"{ask.TASK.format(name=function, module=key.split(':')[0])}\n\n`howwrong brief` prints:\n\n```\n{lab.no_examples(docs.brief(package(name), key))}\n```\n\n{ask.ONLY}"},
                {"role": "assistant", "content": first},
                {"role": "user", "content": f"This is the output of pytest:\n\n```\n{ask.short(said)}\n```\n\nThe code of `{function}`:\n\n```python\n{lab.code({'package': name, 'key': key}, 'right')}\n```\n\n{ask.FINISH}"}]
    try: ask.ask(ask.MODELS[model][0], messages, tag[:-1] + "2")
    except Exception as e: return f"{tag}: {str(e)[:100]}"


def third(job):
    """Third turn, only where a test of the final file still fails or did not run: one more look at the output, as an agent would do."""
    (name, key), model = job; function = key.split(":")[1]; tag = f"{name}__{model}__{function}__"; second = ask.OUT / f"{tag}2.json"; ran = HERE / "runs" / f"{tag}2.json"
    if not second.exists() or not ran.exists(): return
    result = json.loads(ran.read_text())
    if result["tests"] and all(o == "passed" for o in result["tests"].values()): return
    first = json.loads((ask.OUT / f"{tag}1.json").read_text())["text"]; said = json.loads((HERE / "runs" / f"{tag}1.json").read_text())["output"] or "no tests ran"
    lab._cache[name] = package(name)
    messages = [{"role": "system", "content": f"{ask.AGENT}\n\nFollow this skill whenever you write tests:\n\n{ask.SKILL}"},
                {"role": "user", "content": f"{ask.TASK.format(name=function, module=key.split(':')[0])}\n\n`howwrong brief` prints:\n\n```\n{lab.no_examples(docs.brief(package(name), key))}\n```\n\n{ask.ONLY}"},
                {"role": "assistant", "content": first},
                {"role": "user", "content": f"This is the output of pytest:\n\n```\n{ask.short(said)}\n```\n\nThe code of `{function}`:\n\n```python\n{lab.code({'package': name, 'key': key}, 'right')}\n```\n\n{ask.FINISH}"},
                {"role": "assistant", "content": json.loads(second.read_text())["text"]},
                {"role": "user", "content": f"This is the output of pytest for the final file:\n\n```\n{ask.short(result['output'] or 'no tests ran')}\n```\n\nIf a mistake is yours, correct it. {ask.FINISH}"}]
    try: ask.ask(ask.MODELS[model][0], messages, tag + "3")
    except Exception as e: return f"{tag}: {str(e)[:100]}"


if __name__ == "__main__":
    (HERE / "runs").mkdir(exist_ok=True); step, models = sys.argv[1], sys.argv[2].split(","); started = time.time()
    jobs = [(c, m) for c in chosen() for m in models]
    with cf.ThreadPoolExecutor(4 if step in ("test", "final", "last") else 30) as pool:
        problems = [p for p in pool.map({"write": write, "test": test, "finish": finish, "final": lambda j: test(j, 2), "third": third, "last": lambda j: test(j, 3)}[step], jobs) if p]
    print(step, len(jobs), "jobs", round(time.time() - started), "s", problems[:5], "spent", round(sum(json.loads(f.read_text())["cost"] for f in ask.OUT.glob("*.json")), 3))
