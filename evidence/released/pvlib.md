# How wrong could the results be before a test notices?

`pvlib`: 1428 passing tests, 932 test runs in 12 min.

**11 of 316 checked functions could return a result that is 10% wrong, and every test would still pass.**

| Smallest error in the result that a test notices | Functions |
|---|---|
| 0.1% | 290 |
| 1% | 6 |
| 10% | 9 |
| 100% (twice the right value) | 1 |
| none, even twice the right value passes | 10 |

## Results that can be 10% wrong

| Function | A result this wrong still passes | Tests that run it |
|---|---|---|
| `pvsystem.Array.get_iam_diffuse` | 100% (twice the right value) | 4 |
| `pvsystem.PVSystem.get_iam_diffuse` | 100% (twice the right value) | 4 |
| `iotools.tmy.read_tmy2` | 100% (twice the right value) | 1 |
| `temperature.GenericLinearModel.get_generic_linear` | 100% (twice the right value) | 1 |
| `pvsystem.PVSystem.first_solar_spectral_loss` | 10% | 6 |
| `bifacial.utils._angle` | 100% (twice the right value) | 36 |
| `iam._sin_weight` | 100% (twice the right value) | 14 |
| `ivtools.sdm.desoto._system_of_equations_desoto` | 100% (twice the right value) | 3 |
| `tracking._calc_tracker_norm` | 100% (twice the right value) | 2 |
| `iotools.tmy._parsemeta_tmy2` | 100% (twice the right value) | 1 |
| `iotools.tmy._read_tmy2` | 100% (twice the right value) | 1 |

## Tests that compute the expected value with the code's own formula

If the formula is wrong, these tests are wrong in the same way. Take the expected value from a paper, a standard or a worked example.

| Test | Function |
|---|---|
| `tests/test_temperature.py::test_fuentes` | `temperature.fuentes` |

## Not checked

- No test runs 89 functions: `bifacial.pvfactors.pvfactors_timeseries`, `iotools.acis._get_acis`, `iotools.acis.get_acis_available_stations`, `iotools.acis.get_acis_mpe`, `iotools.acis.get_acis_nrcc`, `iotools.acis.get_acis_prism`, `iotools.acis.get_acis_station_data`, `iotools.bsrn._empty_dataframe_from_logical_records`, `iotools.bsrn._parse_bsrn`, `iotools.bsrn.get_bsrn`, `iotools.bsrn.read_bsrn`, `iotools.crn.read_crn`, `iotools.era5._j_to_w`, `iotools.era5._k_to_c`, `iotools.era5._m_to_cm` and 74 more.
- The time limit was reached before 75 functions: `atmosphere.get_absolute_airmass`, `atmosphere.get_relative_airmass`, `irradiance.aoi_projection`, `irradiance.get_extra_radiation`, `ivtools.sde._cocontent`, `ivtools.sde._cocontent_regress`, `ivtools.sde._fit_sandia_cocontent`, `ivtools.sdm._fit_desoto_pvsyst_sandia._calc_theta_phi_exact`, `ivtools.sdm._fit_desoto_pvsyst_sandia._check_converge`, `ivtools.sdm._fit_desoto_pvsyst_sandia._extract_sdm_params`, `ivtools.sdm._fit_desoto_pvsyst_sandia._initial_iv_params`, `ivtools.sdm._fit_desoto_pvsyst_sandia._update_io`, `ivtools.sdm._fit_desoto_pvsyst_sandia._update_iv_params`, `ivtools.sdm._fit_desoto_pvsyst_sandia._update_rsh_fixed_pt`, `ivtools.sdm.pvsyst._fit_pvsyst_sandia_gamma` and 60 more.

<sub>howwrong changes one result or one formula at a time, in memory, and runs the project's own tests. It shows what the tests would miss. It does not show that the code is right.</sub>
