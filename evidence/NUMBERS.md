# Where the numbers in the proposal come from

One line for each number in the text, in the order of the text. "Repeat it" names the command. `python final.py packages` and `python real_results.py` run in `pilot2`, `python results.py` runs in `pilot3`, each after `python -m zipfile -e data.zip .` in that folder. They ask no AI model.

| In the proposal | What it is | Repeat it |
|---|---|---|
| quotes from the AI policy, a pull request and a review of statsmodels | read on 30 December 2026 | the links in `statsmodels/README.md` |
| 17 small changes, 18% instead of 10% | what the two pull requests of statsmodels say; the second one was checked with an own simulation | `statsmodels/README.md`, `statsmodels/seasonality.py` |
| 7, 1,306, 1,248 | merged pull requests of statsmodels from 1 to 29 December 2025 and 2026, and how many of the second name Claude Code | the links in `statsmodels/README.md` |
| 145 pull requests, 8% to 17%, 2.4% to 4.8% | from the cited study | [arXiv:2610.11835](https://arxiv.org/abs/2610.11835) |
| 112 releases, February 2020 to August 2026 | pythermalcomfort with ln(1 + T) | `cases/history.py` |
| about 0.7 °C | error of the index at 40 °C and 80% humidity | `cases/utci.py` |
| all 195 releases since July 2021 | PySDM, the density in the heating formula | `pysdm/heating/releases.py` |
| 10% too much, 46% too little | PySDM, rise of the potential temperature in a parcel that starts at 1000 hPa and at 400 hPa (about 7 km up), against the first law | `pysdm/heating/first_law.py` |
| a temperature compared with itself | PySDM, `test_energy_conservation` | `pysdm/heating/energy_test.py` |
| two hours later | e-mail to the maintainers at 10:04, their correction at 12:00 (Warsaw time), 30 December 2026 | [pull request 2034](https://github.com/open-atmos/PySDM/pull/2034) |
| six packages, 1,327 functions, 48 | smallest error that the tests notice | `released/README.md` |
| five of 49 | pyet functions whose results could double | `released/pyet.md` |
| two of these five differ from the published equations | pyet, two functions against the published equations; in a made-up year of weather they come out a quarter and a third too low | `released/pyet_year.py` |
| two quotes about AI and volunteer reviewers | policies of pyOpenSci and rOpenSci, read on 30 December 2026 | the links in the reference list |
| 168 packages, 22, four | instructions for AI agents | `audit/audit.py`, `audit/packages.json` |
| two quotes from PlasmaPy | the lines that pull request 3505 added to its AGENTS.md on 29 December 2026 | [pull request 3505](https://github.com/PlasmaPy/PlasmaPy/pull/3505) |
| 300 repositories | from the cited study | [SCAM 2026](https://azaidman.github.io/publications/ardicSCAM2026.pdf) |
| 70% against 6% on 60 mistakes | trial by the author of Second Witness | [its README](https://github.com/KarimHassan/second-witness) |
| 66 seconds | the check on pyet, on a machine with four processors | the field `seconds` in `released/pyet.json` |
| 36 functions, four models, 252 pull requests each | experiment 1: functions chosen at random, two low-cost models three times, one of two stronger ones once | `pilot2/plan.json`, `python final.py packages` |
| 19 (8%), 228 (90%) | experiment 1: a failing test exposes the planted mistake | `python final.py packages` |
| 159 (63%), 17 (7%) | experiment 1: a passing test defends the planted mistake | the same |
| 3 (1%), 37 (15%) | experiment 1: a test fails on published code for no good reason (HydroErr repaired) | the same |
| 24 (33%), 68 (94%), 32 (44%), 1 (1%), 0 (0%), 8 (11%) | experiment 2: the same three questions, 72 pull requests each | `python results.py` |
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
| 14, 18 and 27 pull requests | merged in the eight weeks to 29 December 2026 in pythermalcomfort, pvlib and PyLops, changing both code and tests | `pulls/README.md` |
