# Where the numbers in the proposal come from

One line for each number in the text, in the order of the text. "Repeat it" names the command. `python final.py packages` and `python real_results.py` run in `pilot2`, `python results.py` runs in `pilot3`, each after `python -m zipfile -e data.zip .` in that folder. They ask no AI model.

| In the proposal | What it is | Repeat it |
|---|---|---|
| quotes from a pull request and a review of statsmodels | read on 30 December 2026 | the links in `statsmodels/README.md` |
| an AI policy, an author who had read every line | the template of statsmodels asks for both, and the author of pull request 10867 ticked them | [pull request 10867](https://github.com/statsmodels/statsmodels/pull/10867) |
| 17 small changes, 18% instead of 10% | what the two pull requests of statsmodels say; the second one was checked with an own simulation | `statsmodels/README.md`, `statsmodels/seasonality.py` |
| 7, 1,306, 1,248 | merged pull requests of statsmodels from 1 to 29 December 2025 and 2026, and how many of the second name Claude Code | the links in `statsmodels/README.md` |
| 145 pull requests, 8% to 17%, 2.4% to 4.8% | from the cited study | [arXiv:2610.11835](https://arxiv.org/abs/2610.11835) |
| 112 releases, February 2020 to August 2026 | pythermalcomfort with ln(1 + T) | `cases/history.py` |
| about 0.7 °C | error of the index at 40 °C and 80% humidity | `cases/utci.py` |
| all 195 releases since July 2021 | PySDM, the density in the heating formula | `pysdm/heating/releases.py` |
| 10% too much, 46% too little | PySDM, rise of the potential temperature in a parcel that starts at 1000 hPa and at 400 hPa (about 7 km up), against the first law | `pysdm/heating/first_law.py` |
| a temperature compared with itself | PySDM, `test_energy_conservation` | `pysdm/heating/energy_test.py` |
| two hours later | e-mail to the maintainers at 10:04, their correction at 12:00 (Warsaw time), 30 December 2026 | [pull request 2034](https://github.com/open-atmos/PySDM/pull/2034) |
| two quotes of the maintainers of PySDM | their public comment of 30 December 2026 | [pull request 2034](https://github.com/open-atmos/PySDM/pull/2034#issuecomment-8234182917) |
| two quotes of the author of PyLops | an e-mail to the applicant of 30 December 2026, quoted with permission | not public |
| six packages, 1,327 functions, 48 | smallest error that the tests notice | `released/README.md` |
| five of 49 | pyet functions whose results could double | `released/pyet.md` |
| 26% and 34% too low | pyet, `fao_24` and `kimberly_penman` against the published equations, in a made-up year of weather | `released/pyet_year.py` |
| one test that repeats a formula | pyet, `test_et_fao56` and `pm_fao56`: only the mean of two temperatures, so harmless | `released/pyet.md` |
| two quotes about AI and volunteer reviewers | policies of pyOpenSci and rOpenSci, read on 30 December 2026 | the links in the reference list |
| 168 packages, 22, four | instructions for AI agents | `audit/audit.py`, `audit/packages.json` |
| quote from PlasmaPy | a line that pull request 3505 added to its AGENTS.md on 29 December 2026 | [pull request 3505](https://github.com/PlasmaPy/PlasmaPy/pull/3505) |
| an open question whether agents follow such files | the cited study read 300 repositories and names this as future work | [SCAM 2026](https://azaidman.github.io/publications/ardicSCAM2026.pdf) |
| 70% against 6% on 60 mistakes | trial by the author of Second Witness | [its README](https://github.com/KarimHassan/second-witness) |
| 41 tests, 66 seconds | the check on pyet, on a machine with four processors | the fields `tests_passing` and `seconds` in `released/pyet.json` |
| 36 functions, four models, 252 pull requests each | experiment 1: functions chosen at random, two low-cost models three times, one of two stronger ones once | `pilot2/plan.json`, `python final.py packages` |
| 8% (19), 90% (228) | experiment 1: a failing test exposes the planted mistake | `python final.py packages` |
| 63% (159), 7% (17) | experiment 1: a passing test defends the planted mistake | the same |
| 1% (3), 15% (37) | experiment 1: a test fails on published code for no good reason (HydroErr repaired) | the same |
| 33% (24), 94% (68), 44% (32), 1% (1), 0% (0), 11% (8) | experiment 2: the same three questions, 72 pull requests each | `python results.py` |
| 58% and 94%, 32% and 55%, 138 | experiment 1: any warning in a test or in the text, with a planted mistake and on published code; fixed before the first run | `python final.py packages`, `pilot2/results.txt` |
| 55, 39, 44 | the 138 warnings on published code, sorted: right, only a question, false | `python final.py packages` |
| 82 to 98%, 9 to 21%, 88 to 100%, 4 to 19% | 95% intervals, calculated by drawing whole functions again | `python final.py packages`, `python results.py` |
| 91% | experiment 1: the tests written with the instruction alone, before the model saw the code or the check, expose the planted mistake | `python final.py packages`, last lines |
| 133 of 144, 11 of 144 | experiment 2: tests written before the agent saw the code, and not | `python results.py` |
| 14% to 7% | needless failures of the cheapest model, before and after one more round of feedback | `python final.py packages` |
| since 2018 | HydroErr and the ignored option, all 10 releases | `cases/history.py`, `cases/hydroerr_option.py` |
| 0, 1 and 6 of 12, and 0, 7 and 4 | six mistakes that were once published: a failing test exposes them, and a test fails on the corrected code; usual way, toolkit, toolkit with a filled template | `ANSWERS=answers_real PLANFILE=none.json python real_results.py`, stored in `pilot2/real_results.txt` |
| within 30 seconds | the check on the old test of statsmodels, on a machine with four processors | the last command in `statsmodels/README.md` |
| less than USD 10 | AI fees: USD 8.1 for experiment 1 with its trial runs, USD 1.3 for experiment 2 | the field `cost` in `pilot2/data.zip` and `pilot3/data.zip` |
| 500 CI runs in ten projects | another project of the applicant | [oss-ci-machine-time](https://github.com/MichalZajkowski/oss-ci-machine-time) |
| two quotes of the maintainers of pyet | issue 107, opened on 12 December 2026, read on 30 December 2026 | [issue 107](https://github.com/pyet-org/pyet/issues/107) |
| 19 pull requests of an agent | open in pythermalcomfort on 30 December 2026 with the label "ai: unreviewed" | `pulls/README.md` |
| 55 pull requests, 26, 18 and 11 per project | merged in the eight weeks to 29 December 2026 in PyLops, pvlib and pythermalcomfort, changing both code and tests, without four releases that collect the others | `corrected/pulls.json`, the list in `pulls/README.md` |
| thirteen corrected results, two to nine years | read in the 55 pull requests, repeated on the old code, dated with the old releases | `corrected/wrong_results.py`, `corrected/since_when.py` |
| 387 instead of 159 W/m² | pvlib, `gti_dirint`, a south-facing roof on a June evening, before and after pull request 3028 | `corrected/wrong_results.py` |
| three, five and five of the 13 | the check on the code before each correction: it points at a wrong function, the tests were strict, it cannot measure the function | `corrected/corrected.json` |

## In the budget file

| In the notes | What it is | Repeat it |
|---|---|---|
| about 1.6 times as expensive | AI fees of a run in experiment 2 with the instruction, divided by those without it | the field `cost` in `pilot3/data.zip`, folder `logs` |
| USD 0.004 with Claude Haiku 5.5 | the mean fee of a run in experiment 2, both ways together | the same |
| 40 to 80 times | price per word of the strongest models against Claude Haiku 5.5, read on 30 December 2026 | [openrouter.ai/models](https://openrouter.ai/models) |
| 308 and 75 functions | not reached by the check within 12 minutes on a machine with four processors | `released/README.md` |
