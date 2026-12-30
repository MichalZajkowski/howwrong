# How wrong could the results be before a test notices?

`fluids`: 1232 passing tests, 1652 test runs in 12 min.

**12 of 554 checked functions could return a result that is 10% wrong, and every test would still pass.**

| Smallest error in the result that a test notices | Functions |
|---|---|
| 0.1% | 540 |
| 1% | 1 |
| 10% | 1 |
| 100% (twice the right value) | 0 |
| none, even twice the right value passes | 12 |

## Results that can be 10% wrong

| Function | A result this wrong still passes | Tests that run it |
|---|---|---|
| `compressible.isothermal_gas_err_D` | 100% (twice the right value) | 1 |
| `compressible.isothermal_gas_err_P1` | 100% (twice the right value) | 1 |
| `compressible.isothermal_gas_err_P2` | 100% (twice the right value) | 1 |
| `compressible.isothermal_gas_err_P2_basis` | 100% (twice the right value) | 1 |
| `geometry.circle_segment_area_inner` | 100% (twice the right value) | 1 |
| `two_phase.Mandhane_Gregory_Aziz_regime` | 100% (twice the right value) | 1 |
| `compressible._to_solve_Oliphant` | 100% (twice the right value) | 1 |
| `compressible._to_solve_Spitzglass_high` | 100% (twice the right value) | 1 |
| `compressible._to_solve_Spitzglass_low` | 100% (twice the right value) | 1 |
| `numerics._lambertw_err` | 100% (twice the right value) | 1 |
| `packed_tower._Stichlmair_flood_f_and_jac` | 100% (twice the right value) | 1 |
| `packed_tower._Stichlmair_wet_err` | 100% (twice the right value) | 1 |

## Tests that compute the expected value with the code's own formula

If the formula is wrong, these tests are wrong in the same way. Take the expected value from a paper, a standard or a worked example.

| Test | Function |
|---|---|
| `tests/test_compressible.py::test_isentropic_T_rise_compression` | `compressible.isentropic_T_rise_compression` |
| `tests/test_flow_meter.py::test_C_ISA_1932_nozzle` | `flow_meter.C_ISA_1932_nozzle` |
| `tests/test_geometry.py::test_plate_enhancement_factor_fuzz` | `geometry.plate_enlargement_factor` |
| `tests/test_numerics.py::test_chebval_ln_tau` | `numerics.chebval_ln_tau_and_der` |
| `tests/test_numerics.py::test_chebval_ln_tau` | `numerics.chebval_ln_tau_and_der3` |
| `tests/test_numerics.py::test_chebval_ln_tau` | `numerics.chebval_ln_tau` |
| `tests/test_numerics.py::test_chebval_ln_tau` | `numerics.chebval_ln_tau_and_der2` |
| `tests/test_numerics.py::test_exp_cheb_fit_ln_tau` | `numerics.exp_cheb_ln_tau_and_der` |
| `tests/test_numerics.py::test_exp_cheb_fit_ln_tau` | `numerics.exp_cheb_ln_tau` |
| `tests/test_numerics.py::test_exp_cheb_fit_ln_tau` | `numerics.exp_cheb_ln_tau_and_der2` |
| `tests/test_numerics_polynomial_evaluation.py::test_exp_stablepoly_fit_ln_tau` | `numerics.polynomial_evaluation.exp_horner_stable_ln_tau_and_der` |
| `tests/test_numerics_polynomial_evaluation.py::test_exp_stablepoly_fit_ln_tau` | `numerics.polynomial_evaluation.exp_horner_stable_ln_tau_and_der2` |
| ... and 9 more in the JSON file | |

## Not checked

- No test runs 176 functions: `design_climate.IntegratedSurfaceDatabaseStation.__repr__`, `design_climate.SimpleGeolocatorCache.cached_address`, `design_climate.StationDataGSOD.coldest_month`, `design_climate.StationDataGSOD.month_average_temperature`, `design_climate.StationDataGSOD.month_average_windspeed`, `design_climate.StationDataGSOD.warmest_month`, `design_climate.geocode`, `design_climate.geopy_cache`, `design_climate.geopy_geolocator`, `design_climate.get_closest_station`, `design_climate.get_kd_tree`, `design_climate.get_latlongs`, `design_climate.get_station_count`, `design_climate.get_station_year_text`, `design_climate.get_stations` and 161 more.
- The time limit was reached before 308 functions: `atmosphere.ATMOSPHERE_1976.density`, `atmosphere.ATMOSPHERE_1976.gravity`, `atmosphere.ATMOSPHERE_1976.pressure_integral`, `atmosphere.ATMOSPHERE_1976.sonic_velocity`, `atmosphere.ATMOSPHERE_1976.thermal_conductivity`, `atmosphere.ATMOSPHERE_1976.viscosity`, `atmosphere.H_for_P_ATMOSPHERE_1976_err`, `atmosphere._get_extra_radiation_shim`, `atmosphere.airmass`, `atmosphere.solar_irradiation`, `atmosphere.solar_position`, `atmosphere.to_int_airmass`, `atmosphere.to_int_dP_ATMOSPHERE_1976`, `core.Confinement`, `core.Dean` and 293 more.
- 7 functions are compiled with numba or similar and were not checked.
- 1 test files could not be loaded: `tests/test_units.py`.
- 7 tests fail on the code as it is and were left out. Either the test or the code is wrong. Check the expected value against its source before you change the test.

<sub>howwrong changes one result or one formula at a time, in memory, and runs the project's own tests. It shows what the tests would miss. It does not show that the code is right.</sub>
