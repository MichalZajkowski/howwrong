# Does the order survive in an ordinary repository?

In [experiment 1](../pilot2) a script held the code back until the model had written its tests. An agent in a real project can open every file. This second experiment asks whether the instruction still works there. [`PLAN.md`](PLAN.md) holds the question, the setting and the four measures. It was written on 30 December 2026 before the first run.

The same 36 functions with the same planted mistakes, two low-cost models (Claude Haiku 5.5, DeepSeek V4.1 Flash), one run for each function, model, way and version of the code: 288 runs. The model works as an agent with tools. It lists, reads and searches the files of the whole package, writes test files, and runs `pytest` and `python -c`. *With the instruction* it gets [`skill/SKILL.md`](../../skill/SKILL.md) as the `AGENTS.md` of the repository and can also run `howwrong brief` and `howwrong check`. *Without* it gets only the task.

| What the agent did | Without the instruction | With the instruction |
|---|---:|---:|
| The tests were written before the agent saw the code | 0 of 144 (0%) | 133 of 144 (92%) |
| Planted mistake: a failing test exposes it | 24 of 72 (33%) | 68 of 72 (94%) |
| Planted mistake: a passing test defends it | 32 of 72 (44%) | 1 of 72 (1%) |
| Published code: a test fails for no good reason | 0 of 72 (0%) | 8 of 72 (11%) |

With 95% intervals (resampling whole functions):

| | Without | With |
|---|---:|---:|
| The tests were written before the agent saw the code | 0 of 144 (0%) | 133 of 144 (92%) [88% to 97%] |
| Planted mistake: a failing test exposes it | 24 of 72 (33%) [24% to 44%] | 68 of 72 (94%) [88% to 100%] |
| Planted mistake: a passing test defends it | 32 of 72 (44%) [32% to 57%] | 1 of 72 (1%) [0% to 4%] |
| Published code: a test fails for no good reason | 0 of 72 (0%) | 8 of 72 (11%) [4% to 19%] |

For each model:

| | Haiku, without | Haiku, with | DeepSeek, without | DeepSeek, with |
|---|---:|---:|---:|---:|
| The tests were written before the agent saw the code | 0 of 72 (0%) | 71 of 72 (99%) | 0 of 72 (0%) | 62 of 72 (86%) |
| Planted mistake: a failing test exposes it | 5 of 36 (14%) | 33 of 36 (92%) | 19 of 36 (53%) | 35 of 36 (97%) |
| Planted mistake: a passing test defends it | 18 of 36 (50%) | 0 of 36 (0%) | 14 of 36 (39%) | 1 of 36 (3%) |
| Published code: a test fails for no good reason | 0 of 36 (0%) | 2 of 36 (6%) | 0 of 36 (0%) | 6 of 36 (17%) |
| The agent looked at the code at some time | 72 of 72 (100%) | 23 of 72 (32%) | 72 of 72 (100%) | 35 of 72 (49%) |

With the instruction and a planted mistake, a failing test exposed the mistake in 61 of 65 runs in which the order was kept, and in 7 of 7 runs in which it was not. All 144 runs with the instruction used `howwrong brief`, and 131 used `howwrong check`.

**What counts as a needless failure.** Every test that fails on the published code, also when it points to a real gap. `ace`, for example, raises an IndexError when all counts are zero, where its description promises the number of abundant taxa. Only the known mistake in HydroErr is left out, by running the same file on a repaired copy.

**One correction after the runs.** The first evaluation gave 2 of 72 needless failures without the instruction. Both were tests marked `xfail(strict=True)` that had found the real mistake in HydroErr. On the published code they behave as expected, and only on our repaired copy do they fail. The plan counts failures on the published code, so these two are out. No other number changed.

## What this does not show

- The tasks were small: tests for one function that had none. An agent that has just written the code itself, or that works for hours, may behave differently. The pilots have to show that.
- The agent had simple tools made for this trial, not a product such as Claude Code. No internet, at most 20 steps.
- Worked examples were taken out of the descriptions, because they would give the answer away. With them both ways would do better.
- Two low-cost models and one run each. The four measures are about tests only: what the agent wrote in the text of its pull request is not judged here.

## Files

| File | What it does |
|---|---|
| `agent.py` | The agent, its tools and the two prompts. Needs the folder `pilot2` next to it |
| `results.py`, `results.json`, `rows.json` | The four measures, for all runs together and one line for each run |
| `data.zip` | Every step of every run, and the outcome of every test |

```
python -m pip install numpy pytest
python -m zipfile -e data.zip .
PILOT2=../pilot2 python results.py
```

This asks no model. To run the tests or the agents again, install `../pilot2/requirements.txt` first and follow the notes in its README. The trial cost 1.29 US dollars.
