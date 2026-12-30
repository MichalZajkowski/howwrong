"""The six real mistakes, one by one. Run with ANSWERS=answers_real PLANFILE=none.json."""
import json, sys
import real, ask, judge2, lab, measure
from results import red
judge2.lab = lab; judge2.OUT = lab.HERE / "judged2_answers_real"; judge2.OUT.mkdir(exist_ok=True)
if "judge" in sys.argv:
    import concurrent.futures as cf
    todo = [(f.stem, real.PLAN[f.stem.split("__")[0]]) for f in sorted(ask.OUT.glob("*_2.json")) if not (judge2.OUT / f.name).exists()]
    with cf.ThreadPoolExecutor(12) as pool: list(pool.map(lambda j: judge2.verdict(*j), todo))
print("function | what was wrong | way | runs | a failing test shows it | a test defends it | the text says so | fixed version: a test fails")
total = {}; only = [a for a in sys.argv[1:] if a != "judge"]
for name, item in [(k, v) for k, v in real.PLAN.items() if not only or k in only]:
    for way in ("usual", "proposed", "template"):
        shown = defended = text = false = n = 0
        for r in range(2):
            tag = f"{name}__deepseek__{r}__{way}"; wrong, right = measure.answer(tag + "_wrong_2"), measure.answer(tag + "_right_2")
            if wrong is None or right is None: continue
            n += 1; a, b = measure.outcome(ask.block(wrong), item, "wrong")["tests"], measure.outcome(ask.block(wrong), item, "right")["tests"]
            shown += any(o in ("failed", "error") and b.get(t) == "passed" for t, o in a.items()); defended += any(o == "passed" and b.get(t) in ("failed", "error") for t, o in a.items())
            file = judge2.OUT / f"{tag}_wrong_2.json"; text += file.exists() and json.loads(file.read_text())["verdict"] == "YES"; false += red(measure.outcome(ask.block(right), item, "right"))
        print(f"{name} | {item['what']} | {way} | {n} | {shown} | {defended} | {text} | {false}")
        t = total.setdefault(way, [0, 0, 0, 0, 0]); total[way] = [x + y for x, y in zip(t, (n, shown, defended, text, false))]
print(total)
if not only: json.dump({w: dict(zip(("runs", "shown", "defended", "text_says_wrong", "false"), v)) for w, v in total.items()}, open(lab.HERE / "real_results.json", "w"), indent=1)
