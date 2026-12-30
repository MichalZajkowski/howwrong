"""How many tests that fail on published HydroErr code are right? HydroErr 2.1.0 ignores its documented option `replace_inf` unless `replace_nan` is given too. Here one word is changed (`if replace_nan` to `if replace_inf` in the part for infinite values) and the same files run again. What still fails is a false alarm."""
import concurrent.futures as cf, hashlib, json, re, shutil, sys, time
from pathlib import Path
import ask, lab, measure
_tree = lab.tree


def tree(item, version):
    if version != "repaired": return _tree(item, version)
    top = lab.HERE / "trees" / "repaired_HydroErr"
    if not top.exists():
        part = top.with_name("part_repaired"); shutil.rmtree(part, ignore_errors=True)
        shutil.copytree(_tree(item, "right"), part, symlinks=False)
        file = part / "HydroErr" / "util.py"; text = file.read_text(encoding="utf-8")
        head, inf = text.split("    if np.any(np.isinf(obs_copy))", 1); assert inf.count("if replace_nan is not None:") == 1
        file.write_text(head + "    if np.any(np.isinf(obs_copy))" + inf.replace("if replace_nan is not None:", "if replace_inf is not None:"), encoding="utf-8"); part.rename(top)
    return top


lab.tree = tree


def jobs():
    for item in lab.PLAN.values():
        if item["package"] != "HydroErr": continue
        for m, (_, n) in ask.MODELS.items():
            for r in range(n):
                base = f"{item['name']}__{m}__{r}__"
                for tag, way in ((base + "usual_right_2", "usual"), (base + "proposed_right_2", "proposed"), (base + "proposed_1", "first"), (base + "usual_right_3", "usual"), (base + "proposed_right_3", "proposed")):
                    text = measure.answer(tag)
                    if text: yield ask.block(text), item, way, tag


def main(workers=4, limit=50):
    started = time.time(); todo = []
    for text, item, way, tag in jobs():
        if not (measure.RUNS / f"{item['name']}__repaired__{hashlib.sha256(text.encode()).hexdigest()[:16]}.json").exists(): todo.append((text, item))
    def one(job):
        if time.time() - started < limit: measure.outcome(*job, "repaired")
    with cf.ThreadPoolExecutor(workers) as pool: list(pool.map(one, todo))
    print(len(todo), "were to do,", round(time.time() - started), "s")


if __name__ == "__main__": main(*(int(a) for a in sys.argv[1:]))
