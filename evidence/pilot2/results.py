"""All numbers of the second pilot, from the files on disk. No model takes part."""
import collections, json, random, sys
import ask, judge, lab, measure
ITEMS = list(lab.PLAN.values()); NAMES = [i["name"] for i in ITEMS]


def red(run):
    """pytest reported at least one failure or could not load the file."""
    return run["status"] == "not loaded" or any(o in ("failed", "error") for o in run["tests"].values())


def flagged(run, limit=0.25):
    if run["status"] == "not loaded":
        return True
    ran = [o for o in run["tests"].values() if o != "skipped"]
    return bool(ran) and sum(o in ("failed", "error") for o in ran) / len(ran) >= limit


def rows():
    for item in ITEMS:
        for m, (_, n) in ask.MODELS.items():
            for r in range(n):
                base = f"{item['name']}__{m}__{r}__"
                first = measure.answer(base + "proposed_1")
                row = {"name": item["name"], "package": item["package"], "model": m, "repeat": r}
                if first:
                    for v in ("wrong", "right"):
                        run = measure.outcome(ask.block(first), item, v)
                        row[f"rule_{v}"] = flagged(run); row[f"rule_tests_{v}"] = run["tests"]
                for way in ("usual", "proposed"):
                    for v in ("wrong", "right"):
                        tag = f"{base}{way}_{v}_2"; final = measure.answer(tag)
                        if final is None or not (judge.OUT / f"{tag}.json").exists():
                            continue
                        run = measure.outcome(ask.block(final), item, v); said = json.loads((judge.OUT / f"{tag}.json").read_text())["verdict"]
                        k = f"{way}_{v}"
                        row[k + "_red"], row[k + "_said"], row[k + "_status"] = red(run), said, run["status"]
                        row[k] = red(run) or said in ("YES", "EDGE")
                        row[k + "_strict"] = said == "YES"
                        row[k + "_n"] = len(run["tests"])
                        if v == "wrong":
                            other = measure.outcome(ask.block(final), item, "right")["tests"]
                            both = [(o, other.get(t)) for t, o in run["tests"].items()]
                            row[k + "_enforcing"] = sum(a == "passed" and b in ("failed", "error") for a, b in both)
                            row[k + "_catching"] = sum(a in ("failed", "error") and b == "passed" for a, b in both)
                if any(k in row for k in ("usual_wrong", "proposed_wrong", "usual_right", "proposed_right")):
                    yield row


def rate(data, key):
    x = [r[key] for r in data if key in r]
    return (sum(x) / len(x), sum(x), len(x)) if x else (float("nan"), 0, 0)


def interval(data, stat, draws=10000, seed=1):
    by = collections.defaultdict(list)
    for r in data: by[r["name"]].append(r)
    groups = list(by.values()); rng = random.Random(seed); out = []
    # sums per function make 10,000 draws quick
    for _ in range(draws):
        out.append(stat([g for g in rng.choices(groups, k=len(groups))]))
    out = sorted(x for x in out if x == x)
    return out[int(0.025 * len(out))], out[int(0.975 * len(out)) - 1]


def mean_of(key):
    cache = {}
    def one(group):
        k = id(group)
        if k not in cache:
            x = [r[key] for r in group if key in r]; cache[k] = (sum(x), len(x))
        return cache[k]
    def stat(groups):
        s = n = 0
        for g in groups:
            a, b = one(g); s += a; n += b
        return s / n if n else float("nan")
    return stat


def show(data, title):
    print(f"\n## {title}: {len({r['name'] for r in data})} functions, {len(data)} runs of each way\n")
    for label, key in [("alarm on wrong code, usual", "usual_wrong"), ("alarm on wrong code, proposed", "proposed_wrong"), ("false alarm on published code, usual", "usual_right"), ("false alarm on published code, proposed", "proposed_right"),
                       ("25% rule on wrong code", "rule_wrong"), ("25% rule on published code", "rule_right"),
                       ("text says ordinary results are wrong, wrong code, usual", "usual_wrong_strict"), ("text says so, wrong code, proposed", "proposed_wrong_strict"), ("text says so, published code, usual", "usual_right_strict"), ("text says so, published code, proposed", "proposed_right_strict"),
                       ("red tests, wrong code, usual", "usual_wrong_red"), ("red tests, wrong code, proposed", "proposed_wrong_red"), ("red tests, published code, usual", "usual_right_red"), ("red tests, published code, proposed", "proposed_right_red")]:
        p, a, n = rate(data, key)
        if n:
            lo, hi = interval(data, mean_of(key))
            print(f"{label:58s} {a:4d} of {n:4d} = {p:5.1%}  [{lo:.1%}, {hi:.1%}]")
    for a, b, label in [("usual_wrong", "proposed_wrong", "difference on wrong code"), ("usual_right", "proposed_right", "difference in false alarms")]:
        f, g = mean_of(a), mean_of(b)
        lo, hi = interval(data, lambda groups: g(groups) - f(groups))
        print(f"{label:58s} {rate(data, b)[0] - rate(data, a)[0]:+.1%}  [{lo:+.1%}, {hi:+.1%}]")
    for way in ("usual", "proposed"):
        n = sum(r.get(way + "_wrong_n", 0) for r in data); e = sum(r.get(way + "_wrong_enforcing", 0) for r in data); c = sum(r.get(way + "_wrong_catching", 0) for r in data)
        if n: print(f"tests in final files on wrong code, {way}: {n}, defend the mistake {e} ({e/n:.1%}), catch it {c} ({c/n:.1%}), files with a defending test {sum(r.get(way + '_wrong_enforcing', 0) > 0 for r in data)}")


if __name__ == "__main__":
    data = list(rows())
    json.dump(data, open(lab.HERE / "rows.json", "w"))
    show(data, "All models")
    if "models" in sys.argv:
        for m in ask.MODELS: show([r for r in data if r["model"] == m], m)
        for p in sorted({r["package"] for r in data}): show([r for r in data if r["package"] == p], p)
    print("\nstatus of final files:", collections.Counter((k.rsplit("_", 1)[0], v) for r in data for k, v in r.items() if k.endswith("_status") and v != "ok"))
