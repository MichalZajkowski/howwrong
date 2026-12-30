# How wrong could the results be before a test notices?

`pyet`: 41 passing tests, 144 test runs in 2 min.

**5 of 49 checked functions could return a result that is 10% wrong, and every test would still pass.**

| Smallest error in the result that a test notices | Functions |
|---|---|
| 0.1% | 28 |
| 1% | 14 |
| 10% | 2 |
| 100% (twice the right value) | 0 |
| none, even twice the right value passes | 5 |

## Results that can be 10% wrong

| Function | A result this wrong still passes | Tests that run it |
|---|---|---|
| `combination.calculate_all` | 100% (twice the right value) | 1 |
| `combination.kimberly_penman` | 100% (twice the right value) | 1 |
| `combination.thom_oliver` | 100% (twice the right value) | 1 |
| `radiation.fao_24` | 100% (twice the right value) | 1 |
| `radiation.oudin` | 100% (twice the right value) | 1 |

## Tests that compute the expected value with the code's own formula

If the formula is wrong, these tests are wrong in the same way. Take the expected value from a paper, a standard or a worked example.

| Test | Function |
|---|---|
| `tests/testalternative.py::Testalternative::test_blaney_criddle` | `temperature.blaney_criddle` |
| `tests/testalternative.py::Testalternative::test_blaney_criddle1` | `temperature.blaney_criddle` |
| `tests/testfao56.py::TestFAO56::test_calc_rad_sol_in` | `rad_utils.calc_rad_sol_in` |
| `tests/testfao56.py::TestFAO56::test_et_fao56` | `combination.pm_fao56` |

## Not checked

- No test runs 3 functions: `meteo_utils.calc_laieff`, `utils.deg_to_rad`, `utils.show_versions`.

<sub>howwrong changes one result or one formula at a time, in memory, and runs the project's own tests. It shows what the tests would miss. It does not show that the code is right.</sub>
