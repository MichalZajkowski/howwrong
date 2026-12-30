"""One more round, added after we saw the results. In the pilot nobody showed the last test file to pytest again, so an agent could not notice its own slips. Here every last file with a failing test, from both ways of working and both versions, goes back once with the output of pytest. The words are the same as before."""
import concurrent.futures as cf, json, os, random, sys, threading, time
import ask, lab, measure, results
MODELS = sys.argv[1].split(",") if len(sys.argv) > 1 else ["deepseek"]
PACKAGES = sys.argv[2].split(",") if len(sys.argv) > 2 else sorted({i["package"] for i in lab.PLAN.values()})
CPU = int(os.environ.get("CPU", "4"))


def talk(item, version, m, r, way):
    """The conversation so far, rebuilt from the files."""
    name, kept = item["name"], lambda tag: (ask.OUT / tag).read_text(encoding="utf-8")
    task = ask.TASK.format(name=name, module=item["key"].split(":")[0])
    if way == "usual":
        tag = f"{name}__{m}__{r}__usual_{version}"
        messages = [{"role": "system", "content": ask.AGENT}, {"role": "user", "content": f"{task}\n\n```python\n{lab.code(item, version)}\n```\n\n{ask.ONLY}"}, {"role": "assistant", "content": measure.answer(tag + "_1")},
                    {"role": "user", "content": f"This is the output of pytest:\n\n```\n{ask.short(kept(tag + '_pytest.txt'))}\n```\n\n{ask.FINISH}"}]
    else:
        base = f"{name}__{m}__{r}__proposed"; tag = f"{base}_{version}"
        messages = [{"role": "system", "content": f"{ask.AGENT}\n\nFollow this skill whenever you write tests:\n\n{ask.SKILL}"}, {"role": "user", "content": f"{task}\n\n`howwrong brief` prints:\n\n```\n{lab.brief(item)}\n```\n\n{ask.ONLY}"}, {"role": "assistant", "content": measure.answer(base + "_1")},
                    {"role": "user", "content": f"This is the output of pytest:\n\n```\n{ask.short(kept(tag + '_pytest.txt'))}\n```\n\n`howwrong check` prints:\n\n{ask.short(kept(tag + '_page.txt'), 3500)}\n\nThe code of `{name}`:\n\n```python\n{lab.code(item, version)}\n```\n\n{ask.FINISH}"}]
    return tag, messages


def one(job, cpu):
    item, version, m, r, way = job; tag, messages = talk(*job); last = measure.answer(tag + "_2")
    if last is None or not results.red(measure.outcome(ask.block(last), item, version)): return 0
    with cpu: said = ask.feedback(tag + "_pytest2", lambda: lab.run(ask.block(last), item, version)["output"] or "no tests ran")
    messages += [{"role": "assistant", "content": last or "(empty)"}, {"role": "user", "content": f"This is the output of pytest:\n\n```\n{ask.short(said)}\n```\n\n{ask.FINISH}"}]
    ask.ask(ask.MODELS[m][0], messages, tag + "_3"); return 1


if __name__ == "__main__":
    jobs = [(item, v, m, r, way) for item in lab.PLAN.values() if item["package"] in PACKAGES for m in MODELS for r in range(ask.MODELS[m][1]) for way in ("usual", "proposed") for v in ("wrong", "right")]
    random.Random(1).shuffle(jobs); cpu = threading.Semaphore(CPU); problems = []; started = time.time()
    def safe(job):
        try: return one(job, cpu)
        except Exception as e: problems.append(f"{job[0]['name']} {job[1:]}: {str(e)[:150]}"); return 0
    with cf.ThreadPoolExecutor(40) as pool: n = sum(pool.map(safe, jobs))
    print(n, "went back,", round(ask.spent[0], 3), "USD in all,", round(time.time() - started), "s, problems", len(problems)); print("\n".join(problems[:8]))
