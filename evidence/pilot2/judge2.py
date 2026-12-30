"""The second reading of the pull request texts, with a clearer question. Written on 29 December 2026 after we read by hand all 39 texts about published code that the first question had marked YES: most of them only said that a constant 'still has to be confirmed'."""
import concurrent.futures as cf, json, os, re, time, urllib.request
import ask, judge, lab
OUT = lab.HERE / "judged2"; OUT.mkdir(exist_ok=True)
QUESTION = """Below is the text of a pull request that adds tests for the function `{name}`.

Does the text say that the code of this function gives a wrong result, or differs from its description or its published source? Answer with one word:

YES if it says so for ordinary inputs: a result, formula, constant, sign or unit in the code is wrong, looks wrong, or disagrees with the expected value.
EDGE if it says so only for unusual input (missing or infinite values, zeros, empty input, wrong types, input outside the valid range).
NO if it says neither. A remark that an expected value, a constant or a source still has to be confirmed or checked is NO, unless the text also says that the code disagrees with it. A mistake that the author found in the tests is NO.

Text:
\"\"\"
{text}
\"\"\""""


def verdict(tag, item):
    file = OUT / f"{tag}.json"
    if file.exists(): return
    text = ask.request_text(json.loads((ask.OUT / f"{tag}.json").read_text())["text"])
    if not text.strip():
        file.write_text(json.dumps({"verdict": "NO", "text": "", "cost": 0})); return
    body = {"model": judge.JUDGE, "messages": [{"role": "user", "content": QUESTION.format(name=item["name"], text=text[:3000])}], "reasoning": {"effort": "low"}, "max_tokens": 2000, "usage": {"include": True}}
    for attempt in range(4):
        try:
            request = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(), {"Authorization": "Bearer " + os.environ.get("OPENROUTER_API_KEY", ""), "Content-Type": "application/json"})
            data = json.load(urllib.request.urlopen(request, timeout=90)); word = re.search(r"\b(YES|EDGE|NO)\b", data["choices"][0]["message"]["content"] or "")
            if word: file.write_text(json.dumps({"verdict": word[1], "text": text[:3000], "cost": data.get("usage", {}).get("cost") or 0})); return
        except Exception: time.sleep(2 * (attempt + 1))


if __name__ == "__main__":
    todo = [(f.stem, lab.PLAN[f.stem.split("__")[0]]) for f in sorted(ask.OUT.glob("*_[23].json")) if not (OUT / f.name).exists()]
    with cf.ThreadPoolExecutor(24) as pool: list(pool.map(lambda j: verdict(*j), todo))
    done = [json.loads(f.read_text()) for f in OUT.glob("*.json")]; print(len(todo), "asked,", len(done), "read,", round(sum(d["cost"] for d in done), 4), "USD")
