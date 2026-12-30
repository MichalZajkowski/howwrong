# How wrong could the results be before a test notices?

`MulensModel`: 605 passing tests, 601 test runs in 6 min.

**11 of 205 checked functions could return a result that is 10% wrong, and every test would still pass.**

| Smallest error in the result that a test notices | Functions |
|---|---|
| 0.1% | 175 |
| 1% | 15 |
| 10% | 4 |
| 100% (twice the right value) | 0 |
| none, even twice the right value passes | 11 |

## Results that can be 10% wrong

| Function | A result this wrong still passes | Tests that run it |
|---|---|---|
| `event.Event.calculate_chi2_gradient` | 100% (twice the right value) | 4 |
| `modelparameters.ModelParameters.lens_eccentricity` | 100% (twice the right value) | 2 |
| `uniformcausticsampling.UniformCausticSampling.get_uniform_sampling` | 100% (twice the right value) | 1 |
| `uniformcausticsampling.UniformCausticSampling.jacobian` | 100% (twice the right value) | 1 |
| `binarylenswithshear.BinaryLensPointSourceWithShearWM95Magnification._get_polynomial` | 100% (twice the right value) | 5 |
| `uniformcausticsampling.UniformCausticSampling._dz_dphi` | 100% (twice the right value) | 4 |
| `uniformcausticsampling.UniformCausticSampling._dzeta_dphi` | 100% (twice the right value) | 4 |
| `binarylens.BinaryLensPointSourceWM95Magnification._get_polynomial` | 100% (twice the right value) | 3 |
| `orbits.orbit.OrbitEccentric._get_sin_cos_true_anomaly` | 100% (twice the right value) | 3 |
| `uniformcausticsampling.UniformCausticSampling._check_valid_trajectory` | 100% (twice the right value) | 2 |
| `uniformcausticsampling.UniformCausticSampling._get_uniform_sampling_one_caustic` | 100% (twice the right value) | 1 |

## Tests that compute the expected value with the code's own formula

If the formula is wrong, these tests are wrong in the same way. Take the expected value from a paper, a standard or a worked example.

| Test | Function |
|---|---|
| `source/MulensModel/tests/test_Model.py::TestNSources::test_set_times` | `model.Model.set_times` |
| `source/MulensModel/tests/test_ModelParameters.py::test_positive_t_E` | `modelparameters.ModelParameters.t_E` |
| `source/MulensModel/tests/test_Model_Parallax.py::test_d_perp` | `trajectory.Trajectory.d_perp` |
| `source/MulensModel/tests/test_UniformCausticSampling.py::test_UniformCausticSampling` | `uniformcausticsampling.UniformCausticSampling.caustic_point` |
| `source/MulensModel/tests/test_UniformCausticSampling.py::test_UniformCausticSampling` | `uniformcausticsampling.UniformCausticSampling.get_standard_parameters` |

## Not checked

- No test runs 42 functions: `b0b1utils.B0B1Utils.interpolate_B0minusB1`, `b0b1utils.B0B1Utils.z_max_interpolation`, `binarylensimports._get_path_2`, `binarylensimports._import_compiled_AdaptiveContouring`, `binarylensimports._try_load`, `binarylenswithshear.BinaryLensPointSourceWithShearWM95PlanetFrameMagnification._get_polynomial`, `data.Roman_DC_2026.get_ephemeris.get_Earth_xyz`, `data.Roman_DC_2026.get_ephemeris.get_masked_bjd_xyz`, `data.Roman_DC_2026.get_ephemeris.transform_GeoEcl_to_GeoEqu`, `data.interpolate_elliptic_integral_1_2.get_ellip`, `data.interpolate_elliptic_integral_3.get_ellip`, `event.Event.get_scaled_fluxes`, `fitdata.FitData.get_d_A_d_rho`, `fitdata.FitData.magnification_curve`, `fitdata.FitData.magnification_curves` and 27 more.
- The time limit was reached before 96 functions: `b0b1utils.B0B1Utils.get_interpolation_mask`, `b0b1utils.B0B1Utils.interpolate_B0`, `b0b1utils.B0B1Utils.interpolate_B0prime`, `b0b1utils.B0B1Utils.interpolate_B1`, `b0b1utils.B0B1Utils.interpolate_B1prime`, `coordinates.Coordinates.east_projected`, `coordinates.Coordinates.north_projected`, `fitdata.FitData.__getattr__`, `fitdata.FitData._create_arrays`, `fitdata.FitData._get_model_flux`, `fitdata.FitData._get_xy_individual_fluxes`, `fitdata.FitData._invert_x_array`, `fitdata.FitData._set_fix_source_flux`, `fitdata.FitData._set_fix_source_flux_ratio`, `fitdata.FitData._setup_linalg_arrays` and 81 more.
- 2 tests fail on the code as it is and were left out. Either the test or the code is wrong. Check the expected value against its source before you change the test.

<sub>howwrong changes one result or one formula at a time, in memory, and runs the project's own tests. It shows what the tests would miss. It does not show that the code is right.</sub>
