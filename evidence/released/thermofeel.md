# How wrong could the results be before a test notices?

`thermofeel`: 106 passing tests, 184 test runs in 63 s.

**0 of 60 checked functions could return a result that is 10% wrong, and every test would still pass.**

| Smallest error in the result that a test notices | Functions |
|---|---|
| 0.1% | 58 |
| 1% | 1 |
| 10% | 1 |
| 100% (twice the right value) | 0 |
| none, even twice the right value passes | 0 |

## Tests that compute the expected value with the code's own formula

If the formula is wrong, these tests are wrong in the same way. Take the expected value from a paper, a standard or a worked example.

| Test | Function |
|---|---|
| `tests/test_robustness.py::test_pmv_humidity_contract` | `thermofeel.calculate_pmv` |
| `tests/test_scalars.py::TestThermalCalculator::test_summer_simmer_index` | `thermofeel.calculate_summer_simmer_index` |

## Not checked

- 26 tests fail on the code as it is and were left out. Either the test or the code is wrong. Check the expected value against its source before you change the test.

<sub>howwrong changes one result or one formula at a time, in memory, and runs the project's own tests. It shows what the tests would miss. It does not show that the code is right.</sub>
