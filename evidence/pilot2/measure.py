"""Run every test file the models wrote, on the code with the mistake and on the published code. No model takes part."""
import concurrent.futures as cf, hashlib, json, sys, time
import ask, lab
RUNS = lab.HERE / ("runs" if ask.OUT.name == "answers" else "runs_" + ask.OUT.name); RUNS.mkdir(exist_ok=True)


def outcome(text, item, version):
    """The outcome of every test, kept on disk under the file's own fingerprint."""
    name = f"{item['name']}__{version}__{hashlib.sha256(text.encode()).hexdigest()[:16]}.json"
    file = RUNS / name
    if not file.exists():
        result = lab.run(text, item, version, tb="no")
        result.pop("output")
        file.write_text(json.dumps(result))
    return json.loads(file.read_text())


def answer(tag):
    file = ask.OUT / f"{tag}.json"
    return json.loads(file.read_text())["text"] if file.exists() else None


def jobs():
    for item in lab.PLAN.values():
        for m, (_, n) in ask.MODELS.items():
            for r in range(n):
                base = f"{item['name']}__{m}__{r}__"
                first = answer(base + "proposed_1")
                if first:
                    yield ask.block(first), item, ("wrong", "right")
                for way in ("usual", "proposed"):
                    for v in ("wrong", "right"):
                        for turn in "23":  # 3 is the extra round of third.py
                            final = answer(f"{base}{way}_{v}_{turn}")
                            if final:
                                yield ask.block(final), item, ("wrong", "right") if v == "wrong" else ("right",)


def main(workers=4, limit=100):
    started = time.time(); todo = []
    for text, item, versions in jobs():
        for v in versions:
            name = f"{item['name']}__{v}__{hashlib.sha256(text.encode()).hexdigest()[:16]}.json"
            if not (RUNS / name).exists():
                todo.append((text, item, v))
    print(len(todo), "runs to do", flush=True)

    def one(job):
        if time.time() - started < limit:
            outcome(*job); return 1
        return 0
    with cf.ThreadPoolExecutor(workers) as pool:
        done = sum(pool.map(one, todo))
    print(done, "done in", round(time.time() - started), "s")


if __name__ == "__main__":
    main(*(int(a) for a in sys.argv[1:]))
