# Evidence

Everything here was made on 29 and 30 December 2026. Numbers come from the files next to them, and the scripts that compute them need no AI model.

**Who did it.** An AI assistant (Claude) wrote the tool and the scripts, ran the experiments and did the reading, under the direction of the author. Where a page says that something was read or checked by hand, the assistant went through it one by one, without a script or a judging model.

| Folder | Question |
|---|---|
| [`pilot2`](pilot2) | Does the instruction change what an AI agent hands over? 36 functions with one planted mistake each, four models. `PLAN.md` was written before the first run, and its last sections say what was changed later and why. |
| [`wild`](wild) | Does published code do what its description says? 135 functions from eight packages, without planted mistakes. |
| [`released`](released) | How large an error would the tests of released packages miss? The pages printed by `howwrong check`, and a comparison for two functions of pyet. |
| [`audit`](audit) | What do research packages tell AI agents about tests? 168 packages. |
| [`cases`](cases) | Three mistakes that green tests confirmed: since when, and how large? pythermalcomfort, MetPy and HydroErr. And mutmut on the demo package. |
