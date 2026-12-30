"""All numbers of the trial, from the files on disk. No model takes part."""
import collections, concurrent.futures as cf, hashlib, json, re, sys, time
from pathlib import Path
import agent  # finds the second pilot
import lab, repaired, results as second  # `repaired` adds the repaired copy of HydroErr
RUNS = agent.HERE / "runs"; RUNS.mkdir(exist_ok=True); BAD = ("failed", "error")


def outcome(text, item, version):
    file = RUNS / f"{item['name']}__{version}__{hashlib.sha256(text.encode()).hexdigest()[:16]}.json"
    if not file.exists():
        result = lab.run(text, item, version, tb="no"); result.pop("output"); file.write_text(json.dumps(result))
    return json.loads(file.read_text())


def printed(log):
    """The first step in which the agent asked Python for the source of the function itself."""
    for n, s in enumerate(log["steps"]):
        if s.get("tool") == "run" and re.search(r"getsource|__code__", str(s.get("args"))) and re.search(rf"(getsource|__code__)[^\n]*\b{log['item']}\b|\b{log['item']}\b\.__code__|import[^\n]*\b{log['item']}\b( as \w+)?[^\n]*\n?.*getsource\(({log['item']}|f|fn|func)\b", str(s["args"]), re.S): return n


def row(log):
    item, text = lab.PLAN[log["item"]], log["tests"] or ""; saw = [n for n in (log["saw"], printed(log)) if n is not None]; saw = min(saw) if saw else None
    out = {"name": log["item"], "package": log["package"], "model": log["model"], "way": log["way"], "version": log["version"], "file": bool(text), "saw": saw is not None,
           "order": log["wrote"] is not None and (saw is None or log["wrote"] < saw), "values_first": log["wrote"] is not None and (log["ran"] is None or log["wrote"] < log["ran"] or log["steps"][log["ran"]]["args"].get("command", "").strip().startswith("pytest"))}
    if log["version"] == "wrong":
        a, b = (outcome(text, item, v)["tests"] if text else {} for v in ("wrong", "right"))
        out.update(exposed=any(o in BAD and b.get(t) == "passed" for t, o in a.items()), defended=any(o == "passed" and b.get(t) in BAD for t, o in a.items()))
    else:
        out["red"] = second.red(outcome(text, item, "right")) if text else False
        out["needless"] = out["red"] and (item["package"] != "HydroErr" or second.red(outcome(text, item, "repaired")))  # HydroErr: what still fails on the repaired copy
    return out


def main():
    logs = [json.loads(f.read_text()) for f in sorted(agent.LOGS.glob("*.json"))]
    with cf.ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as pool: rows = list(pool.map(row, logs))
    json.dump(rows, open(agent.HERE / "rows.json", "w"), indent=0); out = {"cost": round(sum(l["cost"] for l in logs), 3), "runs": len(logs)}
    for way in ("instruction", "plain"):
        for who in ("all", *agent.MODELS):
            data = [r for r in rows if r["way"] == way and who in ("all", r["model"])]
            if not data: continue
            print(f"\n## {way}, {who}: {len(data)} runs")
            for key, label in (("order", "tests written before the code was seen"), ("values_first", "tests written before the function was run"), ("saw", "code seen at any time"), ("file", "a test file at the end"), ("exposed", "mistake: a failing test exposes it"), ("defended", "mistake: a passing test defends it"), ("needless", "published code: a test fails for no good reason")):
                p, a, n = second.rate(data, key)
                if n: lo, hi = second.interval(data, second.mean_of(key), 4000); print(f"{label:50s} {a:4d} of {n:4d} = {p:6.1%}  [{lo:.1%}, {hi:.1%}]"); out[f"{way}_{who}_{key}"] = {"a": a, "n": n, "p": p, "lo": lo, "hi": hi}
    for kept in (True, False):
        data = [r for r in rows if r["way"] == "instruction" and r["version"] == "wrong" and r["order"] is kept]
        if data: print(f"instruction, wrong code, order {'kept' if kept else 'not kept'}: exposed {sum(r['exposed'] for r in data)} of {len(data)}")
    json.dump(out, open(agent.HERE / "results.json", "w"), indent=1); print("\ncost", out["cost"], "USD,", out["runs"], "runs")


if __name__ == "__main__": main()
