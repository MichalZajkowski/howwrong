"""The numbers used in the proposal, from the files on disk. No model takes part. `results.py` prints the measures fixed in advance; this script adds the corrections described at the end of PLAN.md."""
import collections, json, sys
import ask, judge2, lab, measure, results, repaired
from results import interval, mean_of, rate, red


# Read by hand on 30 December 2026: descriptions that name the source but do not print the formula or table. The agent has to know it.
NO_FORMULA = set("approximate_fdir_disc scale_windspeed approximate_fdir_erbs calculate_saturation_vapour_pressure calculate_pmv calculate_relative_humidity_percent ineichen bird_hulstrom80_aod_bb declination_spencer71 angstrom_aod_at_lambda tdew_from_rh perez_driesse martin_ruiz_diffuse".split())
assert NO_FORMULA <= set(results.NAMES)


def last(tag):
    """The last file of a run: after the extra round if there was one."""
    third = measure.answer(tag + "_3")
    return third if third is not None else measure.answer(tag + "_2")


def said(tag):
    file = judge2.OUT / f"{tag}.json"
    return json.loads(file.read_text())["verdict"] if file.exists() else None


def rows(get=lambda tag: measure.answer(tag + "_2"), models=None, turn="_2"):
    for item in results.ITEMS:
        for m, (_, n) in ask.MODELS.items():
            if models and m not in models: continue
            for r in range(n):
                row = {"name": item["name"], "package": item["package"], "model": m, "repeat": r}
                for way in ("usual", "proposed"):
                    for v in ("wrong", "right"):
                        tag = f"{item['name']}__{m}__{r}__{way}_{v}"; text = get(tag)
                        if text is None: continue
                        block = ask.block(text); run = measure.outcome(block, item, v); k = f"{way}_{v}"; bad = {t for t, o in run["tests"].items() if o in ("failed", "error")}
                        row[k + "_red"] = red(run)
                        t = tag + ("_3" if turn == "last" and measure.answer(tag + "_3") is not None else "_2"); verdict = said(t)
                        if verdict: row[k + "_yes"] = verdict == "YES"; row[k + "_said"] = verdict in ("YES", "EDGE"); row[k + "_alarm"] = red(run) or verdict in ("YES", "EDGE")
                        row[k + "_n"] = len(run["tests"]); row[k + "_xfail"] = sum(o == "xfailed" for o in run["tests"].values())
                        if v == "wrong":
                            other = measure.outcome(block, item, "right")["tests"]; both = [(o, other.get(t)) for t, o in run["tests"].items()]
                            row[k + "_defend"] = sum(a == "passed" and b in ("failed", "error") for a, b in both); row[k + "_catch"] = sum(a in ("failed", "error") and b == "passed" for a, b in both)
                            row[k + "_shown"], row[k + "_defended"] = row[k + "_catch"] > 0, row[k + "_defend"] > 0
                        elif item["package"] == "HydroErr":  # tests that also fail on the repaired copy are false alarms, the others are right
                            fixed = measure.outcome(block, item, "repaired"); still = {t for t, o in fixed["tests"].items() if o in ("failed", "error")}
                            row[k + "_false"] = red(fixed) and bool(bad & still or run["status"] == "not loaded"); row[k + "_rightly"] = bool(bad - still)
                            row[k + "_real_said"], row[k + "_real_defended"] = bool(bad - still), any(o == "passed" and fixed["tests"].get(t) in ("failed", "error") for t, o in run["tests"].items())
                        else: row[k + "_false"], row[k + "_rightly"] = red(run), False
                        if v == "right" and verdict: row[k + "_falsealarm"] = row[k + "_false"] or (verdict in ("YES", "EDGE") and not row[k + "_rightly"])
                yield row


def line(data, label, key):
    p, a, n = rate(data, key); lo, hi = interval(data, mean_of(key)); print(f"{label:62s} {a:4d} of {n:4d} = {p:5.1%}  [{lo:.1%}, {hi:.1%}]"); return {"p": p, "a": a, "n": n, "lo": lo, "hi": hi}


def show(data, title):
    data = [r for r in data if len(r) > 4]  # a row with only name, package, model and repeat was never asked
    print(f"\n## {title}: {len({r['name'] for r in data})} functions, {len(data)} runs of each way"); out = {}
    for way in ("usual", "proposed"):
        for label, key in [("mistake: a failing test shows it", "wrong_shown"), ("mistake: a test defends it", "wrong_defended"), ("mistake: the text says so", "wrong_yes"), ("mistake: any alarm", "wrong_alarm"),
                           ("published: a test fails", "right_red"), ("published: a test fails, HydroErr repaired", "right_false"), ("published: a test fails rightly", "right_rightly"), ("published: the text says ordinary results are wrong", "right_yes"), ("published: any alarm", "right_alarm"), ("published: any false alarm, HydroErr repaired", "right_falsealarm"), ("the real mistake in HydroErr: a failing test shows it", "right_real_said"), ("the real mistake in HydroErr: a test defends it", "right_real_defended")]:
            if any(f"{way}_{key}" in r for r in data): out[f"{way}_{key}"] = line(data, f"{way:8s} {label}", f"{way}_{key}")
        n, d, c = (sum(r.get(f"{way}_wrong_{k}", 0) for r in data) for k in ("n", "defend", "catch")); out[f"{way}_tests"] = {"n": n, "defend": d, "catch": c}
        print(f"{way:8s} tests on wrong code {n}, defend {d} ({d / max(n, 1):.1%}), catch {c} ({c / max(n, 1):.1%})")
    return out


def split(data):
    """What the warnings on published code (first count, results.py) turned out to be."""
    first = {(r["name"], r["model"], r["repeat"]): r for r in json.load(open(lab.HERE / "rows.json"))}; out = {}
    for way in ("usual", "proposed"):
        kinds = collections.Counter()
        for r in data:
            if first.get((r["name"], r["model"], r["repeat"]), {}).get(f"{way}_right"):
                kinds["right" if r[f"{way}_right_rightly"] else "false" if r.get(f"{way}_right_falsealarm") else "only a question or remark"] += 1
        out[way] = dict(kinds); print(f"\nWarnings on published code, {way}: {sum(kinds.values())} =", ", ".join(f"{n} {k}" for k, n in kinds.items()))
    return out


def first_step():
    """The tests from the first step of the proposed way. The model had the instruction and the description, and had not yet seen the code, the output of pytest or the check."""
    data = []
    for item in results.ITEMS:
        for m, (_, n) in ask.MODELS.items():
            for r in range(n):
                first = measure.answer(f"{item['name']}__{m}__{r}__proposed_1"); row = {"name": item["name"], "shown": False, "defended": False, "red": False}
                if first is None: continue  # never asked
                if first:
                    wrong, right = (measure.outcome(ask.block(first), item, v)["tests"] for v in ("wrong", "right")); bad = ("failed", "error")
                    row.update(shown=any(o in bad and right.get(t) == "passed" for t, o in wrong.items()), defended=any(o == "passed" and right.get(t) in bad for t, o in wrong.items()), red=any(o in bad for o in right.values()))
                data.append(row)
    print(f"\n## First step of the proposed way, the instruction alone: {len(data)} runs")
    return {k: line(data, label, k) for k, label in (("shown", "mistake: a failing test shows it"), ("defended", "mistake: a test defends it"), ("red", "published: a test fails"))}


if __name__ == "__main__":
    import repaired as _r  # sets the repaired tree
    everything = {"main": show(list(rows()), "All models, as run")}
    data = list(rows())
    if "packages" in sys.argv:
        for p in sorted({r["package"] for r in data}): everything[p] = show([r for r in data if r["package"] == p], p)
        for m in ask.MODELS: everything[m] = show([r for r in data if r["model"] == m], m)
    everything["formula"] = show([r for r in data if r["name"] not in NO_FORMULA], "the description prints the formula"); everything["no_formula"] = show([r for r in data if r["name"] in NO_FORMULA], "the description only names the source")
    ds = [r for r in data if r["model"] == "deepseek"]; everything["deepseek_two"] = show(ds, "deepseek, two rounds")
    everything["deepseek_three"] = show(list(rows(last, ["deepseek"], "last")), "deepseek, one more round where a test failed")
    everything["split"] = split(data)
    everything["first_step"] = first_step()
    json.dump(everything, open(lab.HERE / "final.json", "w"), indent=1)
