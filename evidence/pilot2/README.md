# Pilot: does the instruction change what an AI agent hands over?

[`PLAN.md`](PLAN.md) holds the questions, the material and the criteria, written before the first run, and at its end everything that was added or changed later, with the time and the reason. This page says what is where and how to repeat it.

## In one table

36 published functions from four packages (thermofeel, HydroErr, pvlib, scikit-bio) with one planted mistake each, four AI models, 252 runs in each way of working.

| What the agent handed over | Usual way | With the instruction and the check |
|---|---:|---:|
| Planted mistake: a failing test shows it | 8% | 90% |
| Planted mistake: a passing test defends it | 63% | 7% |
| Mistake in HydroErr that nobody had planted: a failing test shows it | 17% | 87% |
| Published code, HydroErr repaired: a test fails for no good reason | 1% | 15% |

[`final.txt`](final.txt) has all of these with 95% intervals (resampling whole functions), for each package and each model. [`results.txt`](results.txt) has the measures exactly as they were fixed in advance.

## What went against us

- **The limit for false alarms was missed.** We had allowed alarms in at most 25% of the runs on published code. The first count gave 55%, against 32% the usual way. Many of these alarms were right (the mistake in HydroErr) or only asked for a constant to be confirmed. By the stricter second count 19% were false, against 15% the usual way.
- **The usual way is better than its failing tests suggest.** In 41% of the runs its pull request text mentioned a doubt about the formula, although the tests passed. We count that as an alarm too, and it is in both files.
- **Six real mistakes that maintainers had already fixed** ([`real_results.txt`](real_results.txt)) mostly stayed hidden. A failing test showed them in 1 of 12 runs, the usual way in none. On the corrected versions a test failed in 7 of 12 runs, the usual way in none. The descriptions of these functions name a standard and do not print what it says, so the agent has to guess.
- **One page per function helps, and it has to be a good page.** With the published formula written down for the agent (`templates/`), a failing test showed the mistake in 6 of 12 runs, and 4 runs on the corrected versions had a failing test. In `utci` and `solar_gain` no test showed the mistake: these formulas are too long to calculate by hand, and the line for a known value was empty. Of the 4 failures on corrected versions, two came from a tolerance on our page that is stricter than the published approximation (`utci`). The other two say that `sapm` returns NaN without light for some coefficients, where our page promises 0. The assistant that wrote the pages knew the six mistakes, so this shows what one page can do, not that a maintainer would write it.
- **The gain comes from the instruction, not from the check.** The tests written in the first step, before the model had seen the code or the page of the check, already showed the planted mistake in 230 of 252 runs. What the check adds for tests that an agent writes is not measured here. In that first step our script held the code back. An agent in a real project can open the code first. How often it does that with the instruction is measured in [`pilot3`](../pilot3).
- **The gap depends on the description.** Where it prints the formula, the proposed way showed 97% of the planted mistakes, where it only names a paper 79%.

## Files

| File | What it does |
|---|---|
| `choose.py`, `plan.json` | Picked the functions and mistakes at random, and the result |
| `ask.py` | Asked the models. Both prompts are at the top |
| `lab.py` | Builds the copies with a mistake and runs what the models wrote |
| `judge.py`, `judge2.py`, `hand_labels.py` | A model that reads only the pull request text, its stricter second version, and 44 texts read without knowing the verdict |
| `measure.py`, `results.py` | The measures fixed in advance |
| `repaired.py`, `final.py` | The same runs with HydroErr repaired, and all final numbers |
| `third.py` | One more round of feedback for the cheapest model |
| `get_bugs.py`, `real.py`, `real_results.py` | The six real mistakes |
| `templates/`, `template.py` | The filled one-page templates for the same six functions, and the run that added them to the brief |
| `data.zip` | Every answer of every model, every verdict, and the outcome of every test |

## Repeat the numbers

```
python -m pip install numpy pytest
python -m zipfile -e data.zip .
python final.py packages                                               # final.txt
ANSWERS=answers_real PLANFILE=none.json python real_results.py         # real_results.txt
```

This takes about half a minute and asks no model. The workflow [`numbers`](../../.github/workflows/numbers.yml) does the same on GitHub. To run the tests again, or to ask the models again, install `requirements.txt` first. `ask.py` calls openrouter.ai and needs a key in `OPENROUTER_API_KEY`. The whole pilot cost less than 10 US dollars.
