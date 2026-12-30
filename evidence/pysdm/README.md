# PySDM: a formula that is wrong in every release, and why no test sees it

[PySDM](https://github.com/open-atmos/PySDM) simulates the droplets of a cloud. It was measured here because its formulas sit in small functions with a source next to each, and because its tests are unusually thorough: 1,671 unit tests that pass, a check of units, and smoke tests that repeat published results.

The maintainers were told about the heating formula by e-mail on 30 December 2026. If they find a mistake on this page, it will be corrected here.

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

79 unit tests call this function. All of them pass with the released formula, with the corrected one and with twice the released value. The tests that were made to check the solver cannot see the factor either:

- **The reference uses the same formula.** `test_vs_scipy` compares the solver with a second solution by SciPy. That solution calls `dthd_dt` too.
- **A value is compared with itself.** `test_energy_conservation` keeps `thd0 = env["thd"]` and compares it with `env["thd"]` after the run. That is the same object and not a copy, so the test cannot fail ([`heating/energy_test.py`](heating/energy_test.py)).
- **The density happens to be close to 1.** The comparison with pyrcel starts at 775 hPa and 274 K, where dry air has about 0.98 kg/m³. In version 3.2.0 this test stops with `KeyError: 'RH_percent'` before it compares anything. It is marked as an expected failure, so nobody sees the error.

One line would have found it: a test that `dthd_dt` returns K/s, like the checks of units that PySDM already has for other formulas.

This does not explain the difference from pyrcel that the project discusses in [issue 1246](https://github.com/open-atmos/PySDM/issues/1246). With the corrected formula the supersaturation at 250 m changes only from 0.167% to 0.163%, and pyrcel gives 0.139%.

## All formulas

The unit tests call 213 formulas. [`measure.sh`](measure.sh) doubles one of them at a time in memory and runs the tests that call it.

| With twice the right value | Formulas |
|---|---:|
| a test fails | 142 |
| every unit test passes | 63 |
| the result is 0 or true/false in the tests, so doubling changes nothing | 8 |

Each formula is in [`formulas.csv`](formulas.csv). **This is only about the unit tests.** Many of the 63 are used in the smoke tests, which were not part of this count, and for some, such as small helpers, a wrong result would show at once in use. A formula on the list is not wrong. It is one where a unit test would not tell.

The tests ran without compilation (`NUMBA_DISABLE_JIT=1`), so that a result can be changed. Five unit tests fail in this mode and were left out.
