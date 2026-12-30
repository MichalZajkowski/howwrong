# Second pilot: what we decided before running it

*Who did it: an AI assistant (Claude) under the direction of the author. “By hand” means that the assistant read the items one by one, without a script or a judging model.*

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

## Added on 29 December 2026 at 22:53 UTC, while the models were answering and before anyone looked at a result

- The model that reads the pull request texts is `openai/gpt-6-luna`. It answers YES (ordinary results may be wrong), EDGE (only an unusual input is handled badly) or NO. `judge.py` holds the exact question. YES and EDGE both count as an alarm. The share of YES alone is reported as well.
- Answers cut off at the length limit (9,000 tokens) are asked again once with a limit of 20,000, together with everything that was built on them (219 files). The first pass also stopped at our own spending limit of 6 USD before the last jobs. The second pass finished them with a limit of 6.6 USD.
- `measure.py` and `results.py` compute everything from the files on disk.

## Corrected on 29 December 2026 at 23:47 UTC, after the first look at the results

The first table showed that no test file for scikit-bio could be loaded, on the wrong and on the published code alike. The mistake was ours: the copy of the package that we test did not contain a library file that scikit-bio needs next to it. The models saw an import error instead of the results of their tests, so nothing they did afterwards says anything about the two ways of working.

- The numbers of the other three packages (27 functions) are not affected. We report them on their own as well.
- For the nine scikit-bio functions we repaired the copy, kept every answer of the first turn, and repeated only what came after the broken test run: the second turn, the reading of the pull request texts and the test runs. Prompts, models, repeats and rules are the same.
- The set of broken answers is kept in `cut/skbio_library_missing`.

## Added on 29 December 2026 at 23:58 UTC, after we had seen the results of three packages

These additions cannot count as fixed in advance. The results of the original rules are reported next to them.

- **A second reading of the pull request texts.** We read all 39 texts about published code that the first question had marked YES. Most of them only said that a constant "still has to be confirmed". `judge2.py` asks a clearer question. We then read 44 texts drawn at random without seeing the way of working, the version or the model's answer (`hand_labels.py`). The first question agrees with our reading in 37 of 44, the clearer one in 43 of 44.
- **HydroErr, one real mistake.** Most "false alarms" for HydroErr are about its option `replace_inf`. They are right: the published code ignores this option unless `replace_nan` is given too. `repaired.py` changes that one word in a copy and runs the same files again. What still fails there is a false alarm.
- **One more round.** In the pilot nobody showed the last test file to pytest again, so an agent could not notice its own slips, as it would in daily work. `third.py` sends every last file with a failing test back once, with the output of pytest and the same words as before. This is done for both ways of working and both versions, with `deepseek-v4.1-flash` only, all three repeats, to keep the cost down. We count the same things as before. We expect fewer failing tests on published code. The open question is whether the agent also gives up tests that rightly fail on the wrong code.

## Added on 30 December 2026 at 00:19 UTC

- **Real mistakes.** Six mistakes that were published and later fixed (five in pythermalcomfort, one in pvlib, listed in `real.py`) are tried with `deepseek-v4.1-flash` only, two repeats, because of the cost. "Published code" means here the last version with the mistake, "right code" the version with the fix.
- **Does the description print the formula?** We read the 36 descriptions by hand. 23 print the formula or table, 13 only name the source. `final.py` gives the results for both groups. We thought of this question after seeing the results.

**00:35 UTC, 30 December: six real mistakes, a fault of the tool.** In the first run with real mistakes the page of `howwrong check` was missing for three of the six functions: the tool stopped, because it did not recognise one function of the package as compiled by numba. For `utci` it had nothing to say, because it could not read results with named fields. Both are repaired in the tool, with tests. The second turn of the proposed way is repeated once for these four functions. The answers of the first try stay in the data (`cut/real_first_try`), and both results are reported.

**01:10 UTC, 30 December: the six real mistakes with the template filled in. Written before the run.** The third part of the toolkit is a one-page template in which the person who knows the method writes down the formula, the units and the valid range. Until now nobody had filled it in, and the six real mistakes mostly stayed hidden because the descriptions do not print what the standard says. Question: does a filled template change that?

- Material: the same six functions, one filled template each (`templates/`), about 200 words. The formulas are those of the published sources, as the maintainers use them since their corrections. They are complete, they do not mention that anything is wrong, and the line for a known value stays empty except in `sapm`, where it follows from the definition. Before the run a script compared the formulas with the corrected versions, and they agree.
- Way of working: the same as the proposed way, with the template after the output of `howwrong brief`. The same low-cost model, two runs each.
- Measures: the same as before: a failing test shows the mistake, a passing test defends it, the text names it, a test fails on the corrected version. One attempt, no change to the templates after the first answer.
- What it cannot show: the assistant that wrote the templates knew the six mistakes. A maintainer who fills in a page does not, and may copy a mistake from the code. The pilots have to test that.

## Results of the six real mistakes

Written on 30 December 2026 after the run. Two technical notes: the last three answers for `adaptive_en` did not arrive within the time limit of the connection and were asked again from the fastest provider of the same model. The pages of `howwrong check` for the template runs were made one at a time, because the machine was busy with something else. Neither changes a prompt or a rule.

| 12 runs each | Usual way | Proposed way | Proposed way with the template |
|---|---:|---:|---:|
| A failing test shows the mistake | 0 | 1 | 6 |
| A passing test defends the mistake | 5 | 4 | 1 |
| Corrected version: a test fails | 0 | 7 | 4 |

In the first try of the proposed way, before the tool was repaired, no failing test showed a mistake in any of the 12 runs.

## Added on 30 December 2026 at 01:52 UTC, after a critical reader asked which part of the toolkit does the work

- **The instruction on its own.** The tests from the first step of the proposed way were written with the instruction and the description. The model had not yet seen the code, the output of pytest or the `howwrong` page. `final.py` now counts them as well: they show the planted mistake in 230 of 252 runs (91%), as many as the final tests (228, 90%). So the gain comes from the instruction. This pilot does not show what the check adds, because no run had the instruction without the check in the second step. The check was made for the tests that a project already has, and `evidence/released` shows what it finds there.
