# Does published code do what its description says?

Written on 29 and 30 December 2026.

An AI model (DeepSeek V4.1 Flash, low reasoning effort) saw only the signature and the description of a function, as `howwrong brief` prints them, and wrote tests. Then it saw the output of pytest and the code, corrected its own slips and wrote the text of a pull request. Where a test still failed it got one more round. The functions are 135 from eight packages, drawn at random with a fixed seed (`chosen.json`). The model cost 0.61 USD.

The work of judging starts after that. Every remaining disagreement was checked by running the function against a value calculated from its own description. `reproduce.py` repeats this check for every case we count.

## What we count

A function counts when, for a valid input that its description allows, the newest release either returns a value more than 1% away from what the description says, or fails or returns NaN where the description promises a result. We wrote this rule after reading the first disagreements and before the final count, so it is not a rule fixed in advance.

The difference is not always a mistake in the code. In spotpy `InverseErrorVarianceShapingFactor`, for example, a comment in the code explains the cube, and the description does not mention it. Which side has to change is for the maintainers to decide.

We do not count input types that the description mentions only in passing (a list instead of an array), cases that the description leaves open, and mistakes that are only in the description.

## Result

**In 22 of 135 functions (16%) the newest release does something else than its description says.** We found a public report or fix by other people for 9 of the 22. We looked only after our own check, so these are independent confirmations, and none of the 22 should be read as a discovery without looking at the tracker first.

| Function | What happens | In releases since | Public report (seen on 29 December 2026) |
|---|---|---|---|
| metpy `water_latent_heat_melting` | a term is subtracted instead of added: 21% too high at -15 degC | 1.7.0, April 2025 | [4182](https://github.com/Unidata/MetPy/issues/4182), two open fixes |
| metpy `angle_to_direction` | for one angle the second word is lost: 225 degrees is "South" | 0.11.0, September 2019 | [4261](https://github.com/Unidata/MetPy/issues/4261) |
| neurokit2 `fit_error` | R2 is 0 for a perfect fit and depends on the unit | 0.0.8, January 2020 | [1258](https://github.com/neuropsychology/NeuroKit/pull/1258), merged, not released yet |
| neurokit2 `eog_features` | velocity over duration instead of amplitude over velocity | | [1269](https://github.com/neuropsychology/NeuroKit/pull/1269), open |
| neurokit2 `emg_analyze`, `rsp_analyze` | crash on a table of epochs with pandas 3 | | [1276](https://github.com/neuropsychology/NeuroKit/pull/1276), open |
| neurokit2 `entropy_renyi` | natural logarithm instead of the logarithm to base 2 | | none found |
| neurokit2 `signal_timefrequency` | `mode="complex"` returns real numbers | | none found |
| neurokit2 `entropy_kolmogorov` | NaN when patterns repeat exactly | | none found |
| neurokit2 `ppg_methods` | the default quality method is not filled in | | none found |
| neurokit2 `continuous_wt` | the default call crashes | | none found |
| pyet `kimberly_penman` | the wind function has two misplaced brackets: 2.2 times its own formula in mid-December | 0.1, April 2021 | [111](https://github.com/pyet-org/pyet/pull/111), open |
| pyet `calc_laieff`, `calc_res_surf` | the numbers of the options do not match the description | | none found |
| spotpy `pbias` | opposite sign | 1.2.11, June 2016 | none found |
| spotpy `SkewedStudentLikelihoodHeteroscedastic` | logarithm of a negative number: NaN for all 18 valid settings tried | 1.3.10, October 2017 | [118](https://github.com/thouska/spotpy/issues/118), 2018, closed |
| spotpy `SkewedStudentLikelihoodHeteroscedasticAdvancedARModel` | the same | | none found |
| spotpy `gaussianLikelihoodHomoHeteroDataError` | minus the sum instead of the product, so the worst model wins | | [342](https://github.com/thouska/spotpy/issues/342) |
| spotpy `LikelihoodAR1WithC` | sign reversed, so the worst model wins | | none found, 342 names its sister function |
| spotpy `InverseErrorVarianceShapingFactor` | the logarithm is cubed | | none found |
| spotpy `NashSutcliffeEfficiencyShapingFactor` | crash with NumPy 2 where NaN is promised | | none found |
| climate_indices `sum_to_scale` | rejects the two-dimensional input it describes | | none found |

Not counted: `jensen_haise` in pyet 1.4.0 crashed with one of its two methods, and the maintainers had already fixed it in 1.5.0. In fluids `Cv_to_K` and `K_globe_stop_check_valve_Crane` and in pyet `romanenko` the code is right and the printed formula has a misprint.

## What this does not show

- It is one model, one run and eight packages that we chose. The share says little about other packages.
- The method misses mistakes that the description shares with the code. In pyet the functions `penman` and `fao_24` are reported as wrong in pull request 111, and tests written from their descriptions stayed green.
- The model was often wrong itself. After its last round, tests still failed or could not be run for 45 of the 135 functions.
- It does not show that this is the best way to find mistakes. The author of [Second Witness](https://github.com/KarimHassan/second-witness) tried a similar tool on 60 mistakes from real projects, and an AI review of the code found far more of them.

## Files

`chosen.json` the functions, `scan.py` the steps, `answers/` everything the model wrote, `runs/` the outcome of every test, `reproduce.py` and `requirements.txt` the check of the 22 cases.
