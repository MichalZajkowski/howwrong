# How wrong could the results be before a test notices?

`pythermalcomfort`: 1012 passing tests, 398 test runs in 12 min.

**12 of 137 checked functions could return a result that is 10% wrong, and every test would still pass.**

| Smallest error in the result that a test notices | Functions |
|---|---|
| 0.1% | 109 |
| 1% | 14 |
| 10% | 2 |
| 100% (twice the right value) | 0 |
| none, even twice the right value passes | 12 |

## Results that can be 10% wrong

| Function | A result this wrong still passes | Tests that run it |
|---|---|---|
| `jos3_functions.construction.pass_values_to_jos3_body_parts` | 100% (twice the right value) | 18 |
| `models.jos3.JOS3.t_artery` | 100% (twice the right value) | 18 |
| `models.jos3.JOS3.t_cb` | 100% (twice the right value) | 18 |
| `models.jos3.JOS3.t_fat` | 100% (twice the right value) | 18 |
| `models.jos3.JOS3.t_muscle` | 100% (twice the right value) | 18 |
| `models.jos3.JOS3.t_superficial_vein` | 100% (twice the right value) | 18 |
| `models.jos3.JOS3.t_vein` | 100% (twice the right value) | 18 |
| `plots.matplotlib.psychrometric.PsychrometricPlot.plot` | 100% (twice the right value) | 12 |
| `models.jos3.JOS3.to` | 100% (twice the right value) | 1 |
| `plots.matplotlib._shared._validate_resolution` | 100% (twice the right value) | 65 |
| `plots.matplotlib.adaptive.AdaptivePlot._resolve_bands` | 100% (twice the right value) | 52 |
| `models.ridge_regression_predict_t_re_t_sk._check_ridge_regression_compliance` | 100% (twice the right value) | 7 |

## Tests that compute the expected value with the code's own formula

If the formula is wrong, these tests are wrong in the same way. Take the expected value from a paper, a standard or a worked example.

| Test | Function |
|---|---|
| `tests/test_adaptive_ashrae.py::test_ip_temperature_rounding_preserves_acceptability` | `models.adaptive_ashrae.adaptive_ashrae` |
| `tests/test_adaptive_ashrae.py::test_round_output_never_changes_acceptability` | `models.adaptive_ashrae.adaptive_ashrae` |
| `tests/test_jos3.py::test_fixed_hc` | `jos3_functions.thermoregulation.fixed_hc` |
| `tests/test_jos3.py::test_operative_temp` | `jos3_functions.thermoregulation.operative_temp` |
| `tests/test_jos3.py::test_resp_heat_loss` | `jos3_functions.thermoregulation.resp_heat_loss` |
| `tests/test_sports_heat_stress_risk.py::test_risk_thresholds_match_public_phs_solver` | `models.sports_heat_stress_risk._calc_risk_single_value` |
| `tests/test_thi.py::test_scalar_no_rounding` | `models.thi.thi` |
| `tests/test_utci.py::test_utci_saturation_vapour_pressure_matches_p_sat` | `models.utci.utci` |
| `tests/test_wind_chill_temperature.py::TestWct::test_wct_round_output_false_returns_unrounded` | `models.wind_chill_temperature.wind_chill_temperature` |
| `tests/test_work_capacity_dunne.py::test_heavy_array_and_clipping` | `models.work_capacity_dunne.work_capacity_dunne` |
| `tests/test_work_capacity_dunne.py::test_moderate_and_light_intensity` | `models.work_capacity_dunne.work_capacity_dunne` |
| `tests/test_work_capacity_hothaps.py::test_list_input` | `models.work_capacity_hothaps.work_capacity_hothaps` |
| ... and 11 more in the JSON file | |

## Not checked

- No test runs 18 functions: `_internal.validation._finalize_scalar_or_array`, `classes_return.get_attribute_values`, `cli.main`, `jos3_functions.matrix.remove_body_name`, `jos3_functions.parameters.add_prompt_to_code`, `jos3_functions.parameters.show_out_param_docs`, `jos3_functions.thermoregulation.tetens`, `models.jos3.JOS3._set_ex_q`, `models.jos3.JOS3.body_names`, `models.jos3.JOS3.posture`, `models.jos3.JOS3.r_et`, `models.jos3.JOS3.r_t`, `models.jos3.JOS3.t_body`, `models.jos3.JOS3.tdb`, `models.jos3.JOS3.tr` and 3 more.
- The time limit was reached before 23 functions: `_internal.validation._as_flag`, `_internal.validation._valid_range`, `_internal.validation.validate_type`, `classes_input.BaseInputs._convert_series_to_list`, `classes_return.AutoStrMixin.__getitem__`, `environment.operative_tmp.operative_tmp`, `models.cooling_effect._cooling_effect_vectorised`, `models.cooling_effect.cooling_effect`, `models.phs.phs`, `models.pmv_ppd_ashrae.pmv_ppd_ashrae`, `models.pmv_ppd_iso.pmv_ppd_iso`, `models.set_tmp.set_tmp`, `models.sports_heat_stress_risk._calc_risk_single_value`, `models.sports_heat_stress_risk._phs_scalar`, `models.two_nodes_gagge.two_nodes_gagge` and 8 more.
- 37 functions are compiled with numba or similar and were not checked.

<sub>howwrong changes one result or one formula at a time, in memory, and runs the project's own tests. It shows what the tests would miss. It does not show that the code is right.</sub>
