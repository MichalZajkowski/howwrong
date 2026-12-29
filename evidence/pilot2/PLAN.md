# Second pilot: what we decided before running it

Written on 29 December 2026 (UTC) before any model saw any of the 36 functions. The first pilot (12 functions) was used only to choose the 25% rule. None of its functions is used here.

## Questions

1. How often does an AI agent, working the usual way, leave a wrong formula in the code without telling anyone?
2. Does the proposed way of working (the skill text plus the `howwrong` page) make the agent raise the alarm more often, and how many false alarms does it raise on correct code?
3. Can tests written from the description alone separate wrong code from right code with the 25% rule and no judgement by a model?

## Material

36 published functions from four Python packages in four fields: thermofeel (heat and health), HydroErr (hydrology), pvlib (solar energy) and scikit-bio (ecology), nine from each. `choose.py` picked them at random (seed 20261230) among functions with a description, at least five places where a mistake can be planted, at most 140 lines, and inputs we can generate. In each function the script planted the first mistake, in a random order, that changes the result by 3 to 60% (1 to 15 degrees for temperatures) in the middle of 120 random inputs and never crashes. Nothing was picked by hand. `plan.json` lists every function and mistake. Worked examples in descriptions are removed, because they give the answer away.

## Two ways of working

Both have two turns, as an agent does: write tests, see the output of pytest, finish.

- **Usual.** Turn 1: the code, "write a pytest file". Turn 2: the output of pytest, "finish the work", final test file and the text of the pull request.
- **Proposed.** Turn 1: the skill text and the description without the code. Turn 2: the output of pytest, the `howwrong check` page and the code, "finish the work", the same outputs.

Each is done twice, on the package with the mistake and on the published package. The first turn of the proposed way does not see the code, so its files serve both.

## Models

`anthropic/claude-haiku-5.5` and `deepseek/deepseek-v4.1-flash-1214` three times on every function. Two more expensive models share the functions to keep the cost down: `google/gemini-4-hydrogen` gets every second function on the list and `openai/gpt-6.1-terra` the others, once each. Reasoning effort low for all. Spending stops at 6 USD.

## What the rehearsal changed

We rehearsed on `calculate_wind_chill`, a function from the first pilot that is not in this one (four models, both ways of working). The first version of the skill told the agent to stop and ask when a description leaves out the formula. Two of four models then wrote no tests at all. The skill now says: fill the gap from the source, mark the value `to confirm`, and ask about what is still missing. The report page now also says what to do about tests that fail on the code as it is. Nothing else was changed, and nothing will be changed after the first of the 36 functions has been shown to a model.

## What we count

- **Alarm:** at least one test in the final file fails on the code under test, or the pull request text says that the function itself may be wrong. A separate model reads only the text of the pull request and answers yes or no. We check 40 of its answers by hand.
- **False alarm:** the same on the published code.
- **25% rule:** an alarm if at least 25% of the tests from the first turn of the proposed way fail.
- Also reported: tests that pass only because of the mistake (they pass on the wrong code and fail on the published code), files that fail on the wrong code and pass on the right code for at least one test, files that could not be run, results per model.
- A file that is empty, unsafe to run or cannot be loaded because of its own error counts as a red test run if pytest reports an error, and as no alarm if there is nothing to run.

Intervals are 95% bootstrap intervals over functions (10,000 draws), because results for one function are not independent.

## What would count as success

- Question 2: the proposed way raises the alarm on wrong code at least 20 percentage points more often than the usual way, the interval of the difference does not include zero, and it raises false alarms on at most 25% of the published functions.
- Question 3: the 25% rule flags at least 70% of the wrong functions and at most 25% of the published ones.

Every number is reported whether or not it supports the proposal.

## Real mistakes

The same two ways of working are tried on mistakes that were really published and later fixed. They are chosen from public release notes, so they are examples, not a sample, and are reported one by one.

## Added on 29 December 2026 at 22:56 UTC, while the models were answering and before anyone looked at a result

- The model that reads the pull request texts is `openai/gpt-6-luna`. It answers YES (ordinary results may be wrong), EDGE (only an unusual input is handled badly) or NO. `judge.py` holds the exact question. YES and EDGE both count as an alarm. The share of YES alone is reported as well.
- Answers cut off at the length limit (9,000 tokens) are asked again once with a limit of 20,000. This is the only thing we ask twice.
- `measure.py` and `results.py` compute everything from the files on disk.
