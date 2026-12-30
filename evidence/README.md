# Evidence

Everything here was made on 29 and 30 December 2026. Numbers come from the files next to them, and the scripts that compute them need no AI model.

**Who did it.** An AI assistant (Claude) wrote the tool and the scripts, ran the experiments and did the reading, under the direction of the author. Where a page says that something was read or checked by hand, the assistant went through it one by one, without a script or a judging model.

| Folder | Question |
|---|---|
| [`pilot2`](pilot2) | Does the instruction change what an AI agent hands over? 36 functions with one planted mistake each, four models. `PLAN.md` was written before the first run, and its last sections say what was changed later and why. |
| [`pilot3`](pilot3) | Does an agent keep the order when it can open every file? The same functions and mistakes in an ordinary repository, two models, 288 runs. `PLAN.md` was written before the first run. |
| [`wild`](wild) | Does published code do what its description says? 135 functions from eight packages, without planted mistakes. |
| [`released`](released) | How large an error would the tests of released packages miss? The pages printed by `howwrong check`, and a comparison for two functions of pyet. |
| [`audit`](audit) | What do research packages tell AI agents about tests? 168 packages. |
| [`cases`](cases) | Three mistakes that green tests confirmed: since when, and how large? pythermalcomfort, MetPy and HydroErr. A test template that accepts a wrong operator. And mutmut on the demo package. |
| [`pylops`](pylops) | What can a dot test and an inversion not see? Every operator of PyLops doubled, forward and adjoint. |
| [`pysdm`](pysdm) | What does the check find in a cloud model with more than 1,600 unit tests? A heating formula with one factor too many, in every release, and why each test stays green. |
| [`statsmodels`](statsmodels) | How did a test that repeats a wrong formula get into a careful project, and does the check name it? |
| [`agent-prs`](agent-prs) | What does the check say about two pull requests that an agent wrote? |
| [`pulls`](pulls) | How many pull requests change both code and tests, and how many wait for a person? |
| [`corrected`](corrected) | What did three projects correct in eight weeks, and would the check have pointed there? 55 pull requests, and thirteen results that had been wrong for two to nine years. |

[`NUMBERS.md`](NUMBERS.md) names the source of every number in the proposal.
