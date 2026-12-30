# What did three projects correct in eight weeks, and would the check have pointed there?

Read and measured on 30 December 2026. This page is not a criticism. The mistakes below are known because PyLops and pvlib find, discuss and correct them in the open, most of them with a new test. Any project that looks as carefully will have such a list.

## The pull requests

[`../pulls`](../pulls) lists 59 pull requests that PyLops, pvlib and pythermalcomfort merged from 4 November to 29 December 2026 and that changed both code and tests. Four of them are releases that collect the others (PyLops 845, pythermalcomfort 536, 586 and 591). That leaves 55: 26 of PyLops, 18 of pvlib and 11 of pythermalcomfort.

| What the pull request did | PyLops | pvlib | pythermalcomfort | Together |
|---|---:|---:|---:|---:|
| Corrected a wrong number for an input that the function accepts | 10 | 3 | 0 | **13** |
| Changed what happens with NaN, zero, infinity, a limit or an input type, or an error message | 7 | 10 | 6 | 23 |
| Something else: a new function or option, speed, structure, descriptions, tests | 9 | 5 | 5 | 19 |

The assistant sorted them by title and code before it ran the check on the old code of these pull requests. `pulls.json` has the class of each one.

## The thirteen corrected results

"Other way" is the same quantity from a formula, from geometry, from another library or from the definition, worked out in [`wrong_results.py`](wrong_results.py). For pvlib 3028 there is no second route, so the value after the correction stands there. "Wrong since" is the first release that gives the wrong value. `since_when.py` ran the example on that release and on the one before, which either gives the right value or does not have the function yet.

| Corrected in | Example | Package | Other way | Wrong since |
|---|---|---:|---:|---|
| [pvlib 3069](https://github.com/pvlib/pvlib-python/pull/3069) | `fit_desoto_sandia`: band gap in eV, fitted to curves made with 1.121 | 1.311 | 1.121 | 0.11.2, December 2024 |
| [pvlib 3028](https://github.com/pvlib/pvlib-python/pull/3028) | `gti_dirint`: direct sunlight on a June evening, W/m² | 387 | (159) | 0.6.0, September 2018 |
| [pvlib 2978](https://github.com/pvlib/pvlib-python/pull/2978) | `clearsky.haurwitz`: clear-sky irradiance for the whole number 85°, W/m² | 48 | 48.63 | 0.5.1, October 2017 |
| [PyLops 895](https://github.com/PyLops/pylops/pull/895) | `ps`: weight of the S-wave contrast in a converted-wave reflection at 30° | -0.208 | -0.368 | 1.14.0, July 2021 |
| [PyLops 872](https://github.com/PyLops/pylops/pull/872) | Trace of the 10 x 10 identity matrix, estimated with "rayleigh" probes | 12.6 | 10 | 1.16.0, December 2021 |
| [PyLops 873](https://github.com/PyLops/pylops/pull/873) | `cgls`: `r1norm`, the size of the residual | 0.165 | 2.32 | 1.12.0, November 2020 |
| [PyLops 851](https://github.com/PyLops/pylops/pull/851) | `cgls` with damping and a starting model: first unknown | -0.839 | 0.493 | 2.0.0, October 2022 |
| [PyLops 841](https://github.com/PyLops/pylops/pull/841) | `Kirchhoff`: angle of a ray on a grid of 10 m by 5 m | 63° | 45° | 2.0.0, October 2022 |
| [PyLops 837](https://github.com/PyLops/pylops/pull/837) | `NonStationaryConvolve1D.todense`: one element of the matrix | 5.5 | 1.5 | 2.1.0, March 2023 |
| [PyLops 818](https://github.com/PyLops/pylops/pull/818) | `Convolve2D` with the axes in the order (1, 0): value next to a spike | 0 | 3 | 2.0.0, October 2022 |
| [PyLops 886](https://github.com/PyLops/pylops/pull/886) | `Interp` of kind "sinc" along the default axis: value at a grid point | 6 | 3 | 2.0.0, October 2022 |
| [PyLops 893](https://github.com/PyLops/pylops/pull/893) | `MatrixMult` with a complex sparse matrix in LIL format: adjoint of i | i | -i | 1.7.0, November 2019 |
| [PyLops 869](https://github.com/PyLops/pylops/pull/869) | `NonStationaryConvolve2D` on four processors: smallest value of 30 runs, another one each time | 713 | 961 | 2.1.0, March 2023 |

From the first wrong release to the correction it took 2.0 to 9.1 years, half of them more than four. The size of an example says nothing about how often users met it. Some need an unusual input, such as a whole number (2978), a sparse format (893) or axes in an unusual order (818).

To see them: `pip install "pylops==2.8.0" "pvlib==0.16.1" numba statsmodels`, then `NUMBA_NUM_THREADS=4 python wrong_results.py`. All thirteen appear within about ten seconds. The later releases contain some of the corrections.

Two of them need a word more. For PyLops 873 the old description promised the squared norm, but neither 2.32 nor its square came out. For PyLops 895 the old description printed a third formula: it gives -0.412 for the example.

**Did the tests really pass?** Yes. The older tests are green on the code just before each correction, apart from a few that need packages we had not installed (SPGL1, JAX). With the tests of the correction at least one fails there because of a wrong number, in all thirteen (`measure.py newtests`). PyLops 869 needs numba and four processors for that, because its mistake depends on how they share the work: there the new tests failed in five of seven runs.

## What the check says about the old code

The check ran on the code just before each correction, on the functions that the pull request changed (`measure.py check`).

| On the code before the correction | Number | Which |
|---|---:|---|
| It points at a function that was wrong: 10% too much passes every test, or no test runs it | **3** | PyLops 895: `ps` could return twice the right value, 18 tests run it. PyLops 872: `_sampler_rayleigh` could be 10% wrong. PyLops 837: no test runs `todense` |
| The tests notice 0.1% and were still green on a wrong result | **5** | pvlib 3069: the test had stored the output of the code, 1.3113 eV, for curves made with 1.121 eV. pvlib 3028 and 2978, PyLops 851 and 841: no test had the case, that is a certain position of the sun, whole numbers, damping together with a starting model, a grid with unequal spacing |
| It cannot measure the function yet | **5** | PyLops 873: the method returns nothing. 818 and 893: the mistake is in a constructor. 886: the function returns an operator. 869: compiled code, which no older test used |

After the corrections, with the new tests, the first three functions are no longer on the list: an error of 10% is noticed in all of them.

**What follows from this.** The check finds functions where the tests look away. It cannot find a case that nobody thought of, or a wrong value that a test has stored. There the expected value has to come from the source, and somebody has to ask which inputs the description allows. That is what [the instruction](../../skill/SKILL.md) is for. Whether tests written with it would have exposed these mistakes has not been tried. The project plans to try it with 20 real mistakes in August 2027, and these thirteen are the first candidates.

## Limits

- One reader, the AI assistant, sorted the 55 pull requests from their titles and code. The class was fixed before the results on the old code were known, except for pvlib 3069. Another reader may sort some of them differently.
- Two active projects do not stand for all research software. pythermalcomfort corrected its largest mistake of this kind in August 2026, before these eight weeks ([`../cases`](../cases)).
- The first step ran only the test files that name a changed function. Where the check pointed at a function, a second step ran every test file that can reach it. That was needed: one of four first warnings, for PyLops 841, disappeared.
- `Kirchhoff` also has a version for graphics cards. No test can run it on a machine without one, so it is not counted.
- pvlib ran without numba, because compiled functions cannot be made wrong from outside.

## Files

| File | What it is |
|---|---|
| `wrong_results.py` | The example for each of the thirteen, with the second route |
| `since_when.py` | The same examples on the old releases |
| `pulls.json` | The 59 pull requests with class, commits and changed functions |
| `corrected.json` | The thirteen with dates and the results of the check before and after |
| `measure.py` | Finds the commits and changed functions, runs the check and the new tests |
