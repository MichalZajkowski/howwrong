# PySDM: a formula that is wrong in every release, and why no test sees it

[PySDM](https://github.com/open-atmos/PySDM) simulates the droplets of a cloud. It was measured here because its formulas sit in small functions with a source next to each, and because its tests are unusually thorough: 1,671 unit tests that pass, a check of units, and longer tests that repeat published results.

The maintainers were told about the heating formula by e-mail on 30 December 2026. Two hours later they opened [pull request 2034](https://github.com/open-atmos/PySDM/pull/2034). It takes the factor out, repairs `test_energy_conservation` and the comparison with pyrcel (both described below), and adds checks of the units. This page describes version 3.2.0, before that correction. If somebody finds a mistake here, it will be corrected.

## The heating formula

When vapour condenses, it warms the air. In PySDM 3.2.0 the function [`dthd_dt`](https://github.com/open-atmos/PySDM/blob/main/PySDM/physics/state_variable_triplet/libcloudphplusplus.py) computes this as

```python
return -lv * d_water_vapour_mixing_ratio__dt / const.c_pd / T * thd * rhod
```

The last factor, the density of dry air, does not belong there.

1. **The paper.** The formulas next to it name equations A14 and A15 of the [libcloudph++ 1.0 paper](https://doi.org/10.5194/gmd-8-1677-2015). Equation A13 there is ∂(ρ_d θ)/∂t + ∇·(u ρ_d θ) = −ρ_d θ l_v ṙ_v / (c_pd T). The density on the right belongs to the density on the left, because this is an equation for ρ_d θ. PySDM keeps θ itself in `thd`, so the density has to go: dθ/dt = −θ l_v ṙ_v / (c_pd T).
2. **The units.** PySDM's own check of units gives K kg m⁻³ s⁻¹. The solver adds the result to `thd` as if it were K s⁻¹. ([`heating/units.py`](heating/units.py))
3. **The first law.** A parcel of air rises 1 km and a cloud forms ([`heating/first_law.py`](heating/first_law.py)):

| Start | `thd` rises by | It should rise by | Ratio | Temperature at the top, released and corrected |
|---|---:|---:|---:|---|
| 1000 hPa, 293 K | 5.44 K | 4.93 K | 1.10 | 288.69 K and 288.43 K |
| 700 hPa, 273 K | 3.82 K | 4.55 K | 0.84 | 266.34 K and 266.88 K |
| 400 hPa, 245 K | 0.90 K | 1.66 K | 0.54 | 235.69 K and 236.41 K |

The number in the third column follows the vapour that condensed in the same run. Without the factor the ratio is 1.00 in all three cases.

The line is the same in all 195 releases on PyPI, from 1.4 of July 2021 to 3.2.0 of December 2026 ([`heating/releases.py`](heating/releases.py)), and in the development version on 30 December 2026. The solver for ice uses the same function.

## Why every test is green

80 unit tests call this function. All of them pass with the released formula, with the corrected one, and with a result that is 10% too high. Twice the released value is noticed by one of them, `test_activation_criteria`. It simulates a rising parcel of air and is the slowest of all unit tests. The tests that were made to check the solver cannot see the factor:

- **The reference uses the same formula.** `test_vs_scipy` compares the solver with a second solution by SciPy. That solution calls `dthd_dt` too.
- **A value is compared with itself.** `test_energy_conservation` keeps `thd0 = env["thd"]` and compares it with `env["thd"]` after the run. That is the same object and not a copy, so the test cannot fail ([`heating/energy_test.py`](heating/energy_test.py)).
- **The density happens to be close to 1.** The comparison with pyrcel starts at 775 hPa and 274 K, where dry air has about 0.98 kg/m³. In version 3.2.0 this test stops with `KeyError: 'RH_percent'` before it compares anything. It is marked as an expected failure, so nobody sees the error.

One line would have found it: a test that `dthd_dt` returns K/s, like the checks of units that PySDM already has for other formulas.

This does not explain the difference from pyrcel that the project discusses in [issue 1246](https://github.com/open-atmos/PySDM/issues/1246). With the corrected formula the supersaturation at 250 m changes only from 0.167% to 0.163%, and pyrcel gives 0.139%.

## What the longer tests say about the correction

PySDM also has longer tests that repeat published results. I ran the ones with parcels, with boxes and with one- and two-dimensional flows. With the released formula all 640 checks end as the project expects. **With the corrected formula 26 of them fail, in nine files**, so a correction needs work there too. They do not speak against it:

- **Kreidenweis et al. (2003), liquid water 1,200 m above cloud base.** This amount follows from the first law alone, so it can be calculated without PySDM ([`heating/adiabat.py`](heating/adiabat.py)):

  | g/kg | g = 9.81 m/s² | g = 10 m/s², as the example sets it |
  |---|---:|---:|
  | Without PySDM | 2.20 | 2.24 |
  | PySDM, corrected | 2.20 | 2.24 |
  | PySDM, released | 2.10 | 2.14 |

  The paper has 2.17, and the test allows 2%. The released formula passes only with g = 10, the corrected one only with g = 9.81.
- **Abade and Albuquerque (2024), vapour at 3,013 m.** Without PySDM 0.44 g/kg (0.435 to 0.436), corrected 0.438, released 0.448. The test expects 0.45. This number cannot be read from the paper, because the example uses other updrafts than the paper, as its notebook says. Eight checks of this kind fail.
- **Jensen and Nugent (2017), table 4.** Eight checks fail on the width of the droplet spectrum. At 250 m the paper has 0.41 µm, the released formula gives 0.34 and the corrected one 0.32, and the test allows 20%. The mean radius at 300 m comes closer to the paper: 9.77 µm there, 9.61 released, 9.82 corrected.
- **The seeding example.** Two checks expect more rain, and earlier rain, with seeding than without it. This example has 100 simulated droplets and one fixed random number. With the released formula seeding gives more rain for 19 of 20 random numbers, with the corrected one for 8 of 19 (one run stopped, because a drop outgrew a table). So here the effect itself depends on the formula.
- **The rest** is at the edge of a limit, for example a supersaturation of 1.32% where the test allows 1.3%. Two of them are checks that were expected to fail and now pass.

Left out: `test_fig_s2` after Lowe et al. (2019) and `test_few_steps` after Shipway and Hill (2012), which need more than ten minutes here, and two tests that fail here with both formulas: `test_few_steps` of `deJong_Azimi`, where a drop outgrows a table, and one check of a type in `test_settings` after Shipway and Hill.

[`heating/two_examples.py`](heating/two_examples.py) repeats the first two cases with both formulas.

## All formulas

The unit tests call 218 formulas. [`measure.sh`](measure.sh) doubles one of them at a time in memory and runs the tests that call it.

| With twice the right value | Formulas |
|---|---:|
| a test fails | 155 |
| every unit test passes | 47 |
| the result is 0, true or false, or undefined in the tests, so doubling says nothing | 16 |

Each formula is in [`formulas.csv`](formulas.csv). **This is only about the unit tests.** Many of the 47 are used in the longer tests, which were not part of this count, and for some, such as small helpers, a wrong result would show at once in use. A formula on the list is not wrong. It is one where a unit test would not tell.

The tests ran without compilation (`NUMBA_DISABLE_JIT=1`), so that a result can be changed. Four unit tests fail in this mode and were left out. The plugin is the one of the [version for PySDM's pull requests](../../pysdm).

**Corrected on 30 December 2026, in the evening.** The first version of this page had left one slow test out of the doubling, and it had not seen the tests that call a formula directly. It said that all tests of the heating formula pass with twice the value, and the table above had 142, 63 and 8.
