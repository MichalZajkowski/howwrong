# How wrong could the results be before a test notices?

`pvlib`: 1428 passing tests, 617 test runs in 12 min.

**7 of 210 checked functions could return a result that is 10% wrong, and every test would still pass.**

| Smallest error in the result that a test notices | Functions |
|---|---|
| 0.1% | 189 |
| 1% | 7 |
| 10% | 7 |
| 100% (twice the right value) | 1 |
| none, even twice the right value passes | 6 |

## Results that can be 10% wrong

| Function | A result this wrong still passes | Tests that run it |
|---|---|---|
| `pvsystem.Array.get_iam_diffuse` | 100% (twice the right value) | 4 |
| `pvsystem.PVSystem.get_iam_diffuse` | 100% (twice the right value) | 4 |
| `temperature.GenericLinearModel.get_generic_linear` | 100% (twice the right value) | 1 |
| `pvsystem.PVSystem.first_solar_spectral_loss` | 10% | 6 |
| `iam._sin_weight` | 100% (twice the right value) | 14 |
| `ivtools.sdm.desoto._system_of_equations_desoto` | 100% (twice the right value) | 3 |
| `tracking._calc_tracker_norm` | 100% (twice the right value) | 2 |

## Tests that compute the expected value with the code's own formula

If the formula is wrong, these tests are wrong in the same way. Take the expected value from a paper, a standard or a worked example.

| Test | Function |
|---|---|
| `tests/bifacial/test_ants2d.py::test__apply_sky_diffuse_model` | `irradiance.perez_driesse` |
| `tests/bifacial/test_losses_models.py::test_power_mismatch_deline` | `bifacial.loss_models.power_mismatch_deline` |
| `tests/test_temperature.py::test_fuentes` | `temperature.fuentes` |

## Not checked

- No test runs 89 functions: `bifacial.pvfactors.pvfactors_timeseries`, `iotools.acis._get_acis`, `iotools.acis.get_acis_available_stations`, `iotools.acis.get_acis_mpe`, `iotools.acis.get_acis_nrcc`, `iotools.acis.get_acis_prism`, `iotools.acis.get_acis_station_data`, `iotools.bsrn._empty_dataframe_from_logical_records`, `iotools.bsrn._parse_bsrn`, `iotools.bsrn.get_bsrn`, `iotools.bsrn.read_bsrn`, `iotools.crn.read_crn`, `iotools.era5._j_to_w`, `iotools.era5._k_to_c`, `iotools.era5._m_to_cm` and 74 more.
- The time limit was reached before 181 functions: `atmosphere.alt2pres`, `atmosphere.get_absolute_airmass`, `atmosphere.get_relative_airmass`, `bifacial.ants2d._ants2d_singleside`, `bifacial.ants2d._apply_sky_diffuse_model`, `bifacial.ants2d._shaded_fraction`, `bifacial.ants2d.get_irradiance`, `bifacial.utils._angle`, `bifacial.utils._dist`, `bifacial.utils._obstructed_string_lengths`, `bifacial.utils._unshaded_ground_fraction`, `bifacial.utils._vf_poly`, `bifacial.utils.vf_ground_sky_2d_integ`, `bifacial.utils.vf_row_ground_2d_integ`, `bifacial.utils.vf_row_sky_2d` and 166 more.

<sub>howwrong changes one result or one formula at a time, in memory, and runs the project's own tests. It shows what the tests would miss. It does not show that the code is right.</sub>
