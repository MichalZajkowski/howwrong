# What `function_name` promises

One page, filled in by the person who knows the science, before the tests are written.

| | |
|---|---|
| Purpose | What quantity does it return, in one sentence? |
| Inputs | Name, meaning, unit, allowed range |
| Output | Meaning, unit |
| Formula | As published, with every constant |
| Source | Paper, standard or manual, with page or equation number |
| Valid range | Where does the formula stop being true? What should happen outside? |
| Known value | At least one input and output that does not come from this code. Where is it from? |
| Special cases | Missing values, zero, limits, order of coordinates |
| Good enough | What error would change a conclusion? |

The last line sets the tolerance of the tests, and the size to give to `howwrong check --fail-over`.
