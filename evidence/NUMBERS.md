# Where the numbers in the proposal come from

One line for each number in the text, in the order of the text. "Repeat it" names the command. Commands without a folder run in `evidence/pilot2` after `python -m zipfile -e data.zip .`; they ask no AI model.

| In the proposal | What it is | Repeat it |
|---|---|---|
| 36 functions, four models, 252 runs in each way | functions chosen at random, two low-cost models three times, one of two stronger ones once | `plan.json`, `python final.py packages` |
| 8%, 90% | runs in which a failing test exposes the planted mistake, usual way and with instruction and check | `python final.py packages` |
| 159 (63%), 17 (7%) | runs in which a passing test defends the planted mistake | the same |
| 147 (58%), 238 (94%) | any warning in a test or in the text, planted mistake; fixed before the first run | the same, and `results.txt` |
| 3 (1%), 37 (15%) | runs on published code in which a test fails for no good reason (HydroErr repaired) | `python final.py packages` |
| 81 (32%), 138 (55%) | any warning in a test or in the text, published code; fixed before the first run | the same, and `results.txt` |
| 11, 34, 36 and 55, 39, 44 | the same warnings, sorted: right, only a question, false | `python final.py packages` |
| 91% in the first step | runs in which the tests written with the instruction alone, before the model saw the code or the check, expose the planted mistake | `python final.py packages`, last lines |
| 82 to 98%, 9 to 21% | 95% intervals, calculated by drawing whole functions again | the same |
| one of 12 | runs in which a failing test exposes one of six mistakes that were once published | `ANSWERS=answers_real PLANFILE=none.json python real_results.py`, stored in `real_results.txt` |
| 5, 4, 1 and 0, 7, 4 | the same six functions: a passing test defends the mistake, and a test fails on the corrected code | the same |
| six of 12 | the same six mistakes, with the template filled in | the same, and `templates/`, `template.py` |
| 14% to 7% | needless failures of the cheapest model, before and after one more round of feedback | `python final.py packages` |
| 112 releases, February 2020 to August 2026 | pythermalcomfort with ln(1 + T) | `cases/history.py` |
| about 0.7 °C | error of the index at 40 °C and 80% humidity | `cases/utci.py` |
| April 2025, 21% | MetPy, latent heat of melting at −15 °C | `cases/history.py`, `cases/metpy_melting.py` |
| since 2018 | HydroErr and the ignored option, all 10 releases | `cases/history.py`, `cases/hydroerr_option.py` |
| 19 pull requests of an agent | open in pythermalcomfort on 30 December 2026 with the label "ai: unreviewed" | `pulls/README.md` |
| two quotes of the maintainers of pyet | issue 107, opened on 12 December 2026, read on 30 December 2026 | [issue 107](https://github.com/pyet-org/pyet/issues/107) |
| 145 pull requests, 8% to 17%, 2.4% to 4.8% | from the cited study | [arXiv:2610.11835](https://arxiv.org/abs/2610.11835) |
| 168 packages, 22, four | instructions for AI agents | `audit/audit.py`, `audit/packages.json` |
| two quotes about AI and volunteer reviewers | policies of pyOpenSci and rOpenSci, read on 30 December 2026 | the links in the reference list |
| twice the right value passes all three checks | the test template that PyLops gives to agents | `cases/pylops_checks.py`, `audit/README.md` |
| at least 72, 27, 18, 14, three pull requests | merged in the eight weeks to 29 December 2026 in statsmodels, PyLops, pvlib, pythermalcomfort and pyet, changing both code and tests | `pulls/README.md` |
| two of the 19, 0.1%, two new tests | the check on the two that add or change a formula | `agent-prs/README.md` |
| six packages, 1,327 functions, 48 | smallest error that the tests notice | `released/README.md` |
| five of 49 | pyet functions whose results could double | `released/pyet.md` |
| a quarter and a third too low | two pyet functions against the published equations, one made-up year of weather | `released/pyet_year.py` |
| 12 of 63 operators, zeros since October 2020 | PyLops operators doubled in both directions with every test green, and two tests whose input is zero everywhere | `pylops/README.md`, `pylops/double_both.py`, `pylops/zero_input.py` |
| more than 1,600 unit tests | PySDM 3.2.0: 1,671 pass in the mode that the check needs | `pysdm/README.md`, `pysdm/measure.sh` |
| all 195 releases since July 2021 | PySDM, the density in the heating formula | `pysdm/heating/releases.py` |
| 10% too much, 46% too little | PySDM, rise of the potential temperature in a parcel that starts at 1000 hPa and at 400 hPa, against the first law | `pysdm/heating/first_law.py` |
| a temperature compared with itself | PySDM, `test_energy_conservation` | `pysdm/heating/energy_test.py` |
| 15 of 18 | mutmut on the demo package | `cases/README.md` |
| about 2,000 lines | size of the check | `cat src/howwrong/*.py | wc -l` |
| 70% against 6% on 60 mistakes | trial by the author of Second Witness | [its README](https://github.com/KarimHassan/second-witness) |
