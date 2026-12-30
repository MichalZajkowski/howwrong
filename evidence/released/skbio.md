# How wrong could the results be before a test notices?

`skbio`: 784 passing tests, 562 test runs in 12 min.

**7 of 190 checked functions could return a result that is 10% wrong, and every test would still pass.**

| Smallest error in the result that a test notices | Functions |
|---|---|
| 0.1% | 172 |
| 1% | 7 |
| 10% | 4 |
| 100% (twice the right value) | 3 |
| none, even twice the right value passes | 4 |

## Results that can be 10% wrong

| Function | A result this wrong still passes | Tests that run it |
|---|---|---|
| `diversity._util._get_phylogenetic_kwargs` | 100% (twice the right value) | 31 |
| `stats.composition._base._closure_two` | 100% (twice the right value) | 4 |
| `stats.distance._mantel_gpu._run_mantel_gpu` | 100% (twice the right value) | 2 |
| `stats.distance._mantel._xp_rank_average` | 100% (twice the right value) | 1 |
| `stats.composition._ancombc.ANCOMBCResult._stat_params` | 10% | 9 |
| `diversity.alpha._lladser.lladser_ci` | 10% | 3 |
| `diversity.alpha._lladser.lladser_pe` | 10% | 1 |

## Tests that compute the expected value with the code's own formula

If the formula is wrong, these tests are wrong in the same way. Take the expected value from a paper, a standard or a worked example.

| Test | Function |
|---|---|
| `skbio/diversity/alpha/tests/test_base.py::BaseTests::test_inv_simpson` | `diversity.alpha._base.dominance` |
| `skbio/diversity/alpha/tests/test_base.py::BaseTests::test_kempton_taylor_q` | `diversity.alpha._base.kempton_taylor_q` |
| `skbio/diversity/alpha/tests/test_base.py::BaseTests::test_simpson_e` | `diversity.alpha._base.simpson_e` |
| `skbio/stats/distance/tests/test_permanova.py::PermanovaGpuHostTests::test_assemble_fp_matches_cython` | `stats.distance._permanova.permanova` |

## Not checked

- No test runs 6 functions: `stats.distance._base.PairwiseMatrix._diagonal_kwargs`, `stats.distance._gpu._get_kernel`, `stats.distance._gpu._numba_gpu_module_for`, `stats.distance._mantel_gpu._build_kernel`, `stats.distance._permanova_gpu._build_kernel`, `stats.distance._permanova_gpu._run_permanova_gpu`.
- The time limit was reached before 14 functions: `stats.composition._utils._adjust_pvalues`, `stats.composition._utils._build_dmatrix`, `stats.composition._utils._check_metadata`, `stats.distance._base.DistanceMatrix._normalize_input`, `stats.distance._base.PairwiseMatrix._init_data`, `stats.distance._base.PairwiseMatrix._normalize_input`, `stats.distance._base.PairwiseMatrix.data`, `stats.distance._base.SymmetricMatrix._init_data`, `stats.distance._base.SymmetricMatrix.condensed_form`, `stats.distance._base._build_results`, `stats.distance._base._run_monte_carlo_stats`, `stats.distance._bioenv._scale`, `stats.distance._permdisp._compute_groups`, `stats.distance._permdisp.permdisp`.
- 18 functions are compiled with numba or similar and were not checked.

<sub>howwrong changes one result or one formula at a time, in memory, and runs the project's own tests. It shows what the tests would miss. It does not show that the code is right.</sub>
