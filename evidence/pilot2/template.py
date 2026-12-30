"""The six real mistakes once more: the proposed way, and the template filled in by somebody who knows the method.

The only difference to `ask.proposed` is the filled template (templates/<function>.md) after the output of `howwrong brief`.
Run with ANSWERS=answers_real PLANFILE=none.json."""
import sys, threading, types, urllib.request

import real, ask, lab

plain = urllib.request.urlopen
urllib.request.urlopen = lambda request, timeout=None: plain(request, timeout=500)
FILLED = {name: (lab.HERE / "templates" / f"{name}.md").read_text(encoding="utf-8") for name in real.PLAN}
without = lab.brief
lab.brief = lambda item: without(item) + "\n\nThe person who knows the method has filled in the template for this function:\n\n" + FILLED[item["name"]]


# The answers get `template` instead of `proposed` in their file names.
def ask_under(model, messages, tag, max_tokens=None, _ask=ask.ask):
    return _ask(model, messages, tag.replace("__proposed", "__template")) if max_tokens is None else _ask(model, messages, tag.replace("__proposed", "__template"), max_tokens)


def feedback_under(tag, make, _feedback=ask.feedback):
    return _feedback(tag.replace("__proposed", "__template"), make)


ask.ask, ask.feedback = ask_under, feedback_under
if __name__ == "__main__":
    if sys.argv[1:] == ["first"]:  # only the first turn, which needs no computing time here
        def stop(tag, make): raise RuntimeError("first turn only")
        ask.feedback = stop
    if sys.argv[1:] == ["one"]:  # one package at a time, when the machine is busy with something else
        ask.threading = types.SimpleNamespace(Semaphore=lambda n: threading.Semaphore(1), Lock=threading.Lock)
    ask.main(models=["deepseek"], repeats=2)
