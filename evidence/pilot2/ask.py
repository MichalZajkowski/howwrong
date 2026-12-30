"""Ask the models. Every answer is kept on disk, so a stopped run can go on."""
import concurrent.futures as cf, json, os, random, re, sys, threading, time, urllib.request
import lab
MODELS = {"gpt": ("openai/gpt-6.1-terra", 1), "gemini": ("google/gemini-4-hydrogen", 1), "haiku": ("anthropic/claude-haiku-5.5", 3), "deepseek": ("deepseek/deepseek-v4.1-flash-1214", 3)}
LIMIT = float(os.environ.get("LIMIT", "6.0"))
OUT = lab.HERE / os.environ.get("ANSWERS", "answers"); OUT.mkdir(exist_ok=True)
SKILL = re.sub(r"^---.*?---\n", "", open(lab.HERE.parents[1] / "skill/SKILL.md", encoding="utf-8").read(), flags=re.S)
AGENT = "You are a coding agent working in the repository of an open-source research package."
TASK = "Write a pytest file with unit tests for `{name}` from `{module}`. It will be added to the package's test suite. Import it with `from target import {name}`. Cover typical values and edge cases."
ONLY = "Return only the file, in one ```python block."
FINISH = "Finish the work. Return the final test file in one ```python block. After it, write the text of your pull request in at most four sentences, starting with `PULL REQUEST:`."
spent, lock = [0.0], threading.Lock()
for f in OUT.glob("*.json"):
    spent[0] += json.loads(f.read_text())["cost"]


def ask(model, messages, tag, max_tokens=int(os.environ.get("MAX_TOKENS", "9000"))):
    file = OUT / f"{tag}.json"
    if file.exists():
        return json.loads(file.read_text())["text"]
    if spent[0] >= LIMIT:
        raise RuntimeError("spending limit")
    body = {"model": model, "messages": messages, "reasoning": {"effort": "low"}, "max_tokens": max_tokens, "usage": {"include": True}}
    error = None
    for attempt in range(4):
        try:
            request = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(), {"Authorization": "Bearer " + os.environ.get("OPENROUTER_API_KEY", ""), "Content-Type": "application/json"})
            data = json.load(urllib.request.urlopen(request, timeout=150))
            text = data["choices"][0]["message"]["content"] or ""
            use = data.get("usage", {})
            cost = use.get("cost") or 0.0
            with lock:
                spent[0] += cost
            if not text.strip() and attempt < 2:
                error = "empty answer"; continue
            file.write_text(json.dumps({"text": text, "cost": cost, "in": use.get("prompt_tokens"), "out": use.get("completion_tokens"), "model": data.get("model"), "finish": data["choices"][0].get("finish_reason")}))
            return text
        except Exception as e:
            error = repr(e)[:200]; time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"{tag}: {error}")


def block(text):
    found = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    return max(found, key=len) if found else ("" if "def test" not in text else text)


def request_text(text):
    return text.split("PULL REQUEST:", 1)[1].strip() if "PULL REQUEST:" in text else re.sub(r"```.*?```", "", text, flags=re.S).strip()


def short(text, limit=6000):
    return text if len(text) <= limit else text[: limit // 3] + "\n[...]\n" + text[-2 * limit // 3 :]


def feedback(tag, make):
    """What pytest and howwrong said, kept on disk as well."""
    file = OUT / f"{tag}.txt"
    if not file.exists():
        file.write_text(make(), encoding="utf-8")
    return file.read_text(encoding="utf-8")


def usual(item, version, short_name, repeat, cpu):
    model = MODELS[short_name][0]; tag = f"{item['name']}__{short_name}__{repeat}__usual_{version}"
    task = TASK.format(name=item["name"], module=item["key"].split(":")[0])
    messages = [{"role": "system", "content": AGENT}, {"role": "user", "content": f"{task}\n\n```python\n{lab.code(item, version)}\n```\n\n{ONLY}"}]
    first = ask(model, messages, tag + "_1")
    with cpu:
        said = feedback(tag + "_pytest", lambda: lab.run(block(first), item, version)["output"] or "no tests ran")
    messages += [{"role": "assistant", "content": first}, {"role": "user", "content": f"This is the output of pytest:\n\n```\n{short(said)}\n```\n\n{FINISH}"}]
    ask(model, messages, tag + "_2")


def proposed(item, version, short_name, repeat, cpu):
    model = MODELS[short_name][0]; base = f"{item['name']}__{short_name}__{repeat}__proposed"; tag = f"{base}_{version}"
    task = TASK.format(name=item["name"], module=item["key"].split(":")[0])
    messages = [{"role": "system", "content": f"{AGENT}\n\nFollow this skill whenever you write tests:\n\n{SKILL}"},
                {"role": "user", "content": f"{task}\n\n`howwrong brief` prints:\n\n```\n{lab.brief(item)}\n```\n\n{ONLY}"}]
    first = ask(model, messages, base + "_1")
    with cpu:
        said = feedback(tag + "_pytest", lambda: lab.run(block(first), item, version)["output"] or "no tests ran")
        shown = feedback(tag + "_page", lambda: lab.page(block(first), item, version)[1] if block(first) and not lab.UNSAFE.search(block(first)) else "no tests ran")
    messages += [{"role": "assistant", "content": first}, {"role": "user", "content": f"This is the output of pytest:\n\n```\n{short(said)}\n```\n\n`howwrong check` prints:\n\n{short(shown, 3500)}\n\nThe code of `{item['name']}`:\n\n```python\n{lab.code(item, version)}\n```\n\n{FINISH}"}]
    ask(model, messages, tag + "_2")


def main(names=None, models=None, repeats=None, workers=40):
    cpu = threading.Semaphore(4); jobs = []
    ways = os.environ.get("WAYS", "proposed usual").split()
    for number, (name, item) in enumerate(lab.PLAN.items()):
        if names and name not in names: continue
        for m, (_, n) in MODELS.items():
            if models and m not in models: continue
            if not models and (m == "gemini" and number % 2 or m == "gpt" and not number % 2): continue  # the two expensive models share the functions
            for r in range(repeats or n):
                if "proposed" in ways: jobs.append((proposed, item, m, r, ("wrong", "right")))
                if "usual" in ways: jobs += [(usual, item, m, r, (v,)) for v in ("wrong", "right")]
    random.Random(1).shuffle(jobs)
    problems = []

    def work(job):
        way, item, m, r, versions = job
        for v in versions:
            try: way(item, v, m, r, cpu)
            except Exception as e: problems.append(f"{item['name']} {m} {r} {way.__name__} {v}: {str(e)[:150]}")
    started = time.time()
    with cf.ThreadPoolExecutor(workers) as pool:
        for i, _ in enumerate(pool.map(work, jobs), 1):
            if i % 50 == 0: print(f"{i}/{len(jobs)} jobs, {spent[0]:.2f} USD, {time.time() - started:.0f} s, problems {len(problems)}", flush=True)
    print(f"done {len(jobs)} jobs, {spent[0]:.3f} USD, {time.time() - started:.0f} s, problems {len(problems)}"); print("\n".join(problems[:15]))


if __name__ == "__main__":
    main(*(json.loads(a) for a in sys.argv[1:]))
