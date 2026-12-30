# How many pull requests could a pilot group bring?

Counted on 30 December 2026 on the public pages of GitHub: pull requests merged from 4 November to 29 December 2026 (eight weeks).

| Project | Merged | Changed both Python code of the package and tests |
|---|---:|---:|
| [statsmodels/statsmodels](https://github.com/statsmodels/statsmodels) | at least 100 | at least 72 |
| [PyLops/pylops](https://github.com/PyLops/pylops) | 48 | 27 |
| [pvlib/pvlib-python](https://github.com/pvlib/pvlib-python) | 37 | 18 |
| [pythermalcomfort/pythermalcomfort](https://github.com/pythermalcomfort/pythermalcomfort) | 24 | 14 |
| [clawpack/geoclaw](https://github.com/clawpack/geoclaw) | 29 | 15 |
| [pyet-org/pyet](https://github.com/pyet-org/pyet) | 4 | 3 |

A pull request counts in the last column when its list of changed files has at least one Python file of the package (not only `__init__.py` or a version file) and at least one file in a test folder or with a name that starts with `test_`. For statsmodels only the 100 newest were looked at. Whether an AI agent took part is not known. Four of these pull requests are releases that collect others: PyLops 845 and pythermalcomfort 536, 586 and 591. Without them PyLops has 26 and pythermalcomfort 11. What the 55 of PyLops, pvlib and pythermalcomfort did is in [`corrected`](../corrected).

This is an upper limit for the pilots, because not every change of code is a change of a formula. It shows that large packages have enough of them in eight weeks, and that a small one needs the rule for merged pull requests in [`PILOT.md`](../../PILOT.md).

## Pull requests that wait for a person

pythermalcomfort lets an agent work through a list of approved issues, one pull request for each ([pull request 598](https://github.com/pythermalcomfort/pythermalcomfort/pull/598)). On 30 December 2026 at 02:01 UTC, 21 open pull requests of the project had the label "ai: unreviewed". The account `claude[bot]` had opened 19 of them since 18 December: 602 and 609 to 626. The numbers were the same at 02:52 UTC. Going by the titles, twelve change documentation and two, 623 and 626, add or change a formula.

| Pull request | Title |
|---|---|
| 626 | feat(environment): add mean_radiant_tmp_surfaces, mean radiant temperature from surface temperatures and view factors |
| 625 | feat(inputs): raise for infinite and impossible inputs, return NaN for NaN in every model |
| 624 | fix(operative_tmp): raise ValueError for a negative air speed under both standards |
| 623 | fix(adaptive_ashrae): apply the cooling effect only where the band's base upper limit is 25 °C or more |
| 622 | docs(phs): explain what a_p and f_r mean and what their defaults assume |
| 621 | docs(two_nodes_gagge): say that the model simulates a fixed 1-hour exposure and does not check convergence |
| 620 | docs(heat_index_lu): say why stress_category is None |
| 619 | docs(pet_steady): say that met is work metabolism added to basal metabolism |
| 618 | docs(phs): say that both water-loss limits are identical under ISO 7933:2023 |
| 617 | refactor(types): add a shared CategoricalOutput alias for categorical model outputs |
| 616 | refactor(humidex, sports_heat_stress_risk): classify with _CategoryBins and register in _MODEL_REGIONS |
| 615 | docs(heat_index_rothfusz): say how the function differs from the NWS procedure |
| 614 | docs: cite the original sources and align scope statements with them |
| 613 | docs: document calculate_ce, rounding, default units and raised errors |
| 612 | docs(pmv_ppd_ashrae, solar_gain, wind_chill_temperature): restore what the sources say |
| 611 | docs(phs): say that t_re can rise with air speed |
| 610 | docs(at, utci, pet_steady): correct the AT definition, cite Steadman 1994 and Bröde 2012, and state the height of v |
| 609 | fix(two_nodes_gagge): cap the SET and ET loops and return NaN when they do not converge |
| 602 | docs: fix docstring errors in psy_ta_rh, pmv_athb, JOS3, clo_dynamic_iso and clo_total_insulation |

## The pull requests in the last column

**statsmodels/statsmodels:** 12692, 12689, 12687, 12686, 12684, 12683, 12680, 12672, 12671, 12665, 12664, 12663, 12660, 12658, 12656, 12655, 12654, 12653, 12652, 12651, 12650, 12649, 12648, 12647, 12646, 12645, 12643, 12641, 12639, 12634, 12633, 12632, 12631, 12630, 12629, 12628, 12627, 12626, 12625, 12624, 12622, 12618, 12617, 12615, 12614, 12613, 12612, 12610, 12609, 12608, 12607, 12606, 12603, 12602, 12601, 12599, 12598, 12596, 12595, 12594, 12593, 12592, 12591, 12587, 12586, 12581, 12579, 12580, 12578, 12577, 12576, 12575

**PyLops/pylops:** 898, 896, 895, 894, 893, 887, 886, 885, 882, 873, 872, 871, 870, 869, 864, 860, 859, 858, 851, 849, 845, 841, 840, 837, 836, 818, 813

**pvlib/pvlib-python:** 3069, 3062, 3028, 3024, 3009, 3005, 2999, 2987, 2981, 2979, 2978, 2977, 2976, 2975, 2948, 2942, 2931, 2878

**pythermalcomfort/pythermalcomfort:** 595, 591, 589, 586, 585, 581, 569, 564, 549, 546, 541, 540, 536, 495

**clawpack/geoclaw:** 804, 803, 798, 795, 793, 790, 787, 786, 784, 780, 769, 765, 763, 762, 640

**pyet-org/pyet:** 110, 109, 99
