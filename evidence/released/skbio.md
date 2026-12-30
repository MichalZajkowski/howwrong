# How wrong could the results be before a test notices?

`skbio`: 784 passing tests, 627 test runs in 12 min.

**16 of 215 checked functions could return a result that is 10% wrong, and every test would still pass.**

| Smallest error in the result that a test notices | Functions |
|---|---|
| 0.1% | 186 |
| 1% | 8 |
| 10% | 5 |
| 100% (twice the right value) | 3 |
| none, even twice the right value passes | 13 |

## Results that can be 10% wrong

| Function | A result this wrong still passes | Tests that run it |
|---|---|---|
| `stats.distance._permanova.permanova` | 100% (twice the right value) | 32 |
| `table._tabular._create_table` | 100% (twice the right value) | 32 |
| `table._tabular._create_table_1d` | 100% (twice the right value) | 32 |
| `table._tabular._to_host` | 100% (twice the right value) | 32 |
| `diversity._util._get_phylogenetic_kwargs` | 100% (twice the right value) | 31 |
| `stats.distance._permdisp.permdisp` | 100% (twice the right value) | 26 |
| `stats.ordination._principal_coordinate_analysis._host_partial_eigh` | 100% (twice the right value) | 18 |
| `stats.distance._anosim.anosim` | 100% (twice the right value) | 6 |
| `stats.composition._base._closure_two` | 100% (twice the right value) | 4 |
| `stats.ordination._principal_coordinate_analysis._fsvd` | 100% (twice the right value) | 3 |
| `stats.distance._mantel_gpu._run_mantel_gpu` | 100% (twice the right value) | 2 |
| `stats.distance._mantel._xp_rank_average` | 100% (twice the right value) | 1 |
| ... and 4 more in the JSON file | | |

## Tests that compute the expected value with the code's own formula

If the formula is wrong, these tests are wrong in the same way. Take the expected value from a paper, a standard or a worked example.

| Test | Function |
|---|---|
| `venv/lib/python3.12/site-packages/skbio/diversity/alpha/tests/test_base.py::BaseTests::test_inv_simpson` | `diversity.alpha._base.dominance` |
| `venv/lib/python3.12/site-packages/skbio/diversity/alpha/tests/test_base.py::BaseTests::test_kempton_taylor_q` | `diversity.alpha._base.kempton_taylor_q` |
| `venv/lib/python3.12/site-packages/skbio/diversity/alpha/tests/test_base.py::BaseTests::test_simpson_e` | `diversity.alpha._base.simpson_e` |
| `venv/lib/python3.12/site-packages/skbio/stats/distance/tests/test_permanova.py::PermanovaGpuHostTests::test_assemble_fp_matches_cython` | `stats.distance._permanova.permanova` |

## Not checked

- No test runs 797 functions: `_base.ElasticLines.to_str`, `alignment._distance._get_preset`, `alignment._distance.align_dists`, `alignment._indexing.TabularMSAILoc._get_sequence`, `alignment._indexing.TabularMSAILoc._slice_sequences`, `alignment._indexing.TabularMSAILoc.is_scalar`, `alignment._indexing.TabularMSALoc._get_sequence`, `alignment._indexing.TabularMSALoc._has_fancy_index`, `alignment._indexing.TabularMSALoc._slice_sequences`, `alignment._indexing.TabularMSALoc.is_scalar`, `alignment._indexing._Indexing.__call__`, `alignment._indexing._Indexing.__getitem__`, `alignment._indexing._Indexing._assert_bool_vector_right_size`, `alignment._indexing._Indexing._convert_ellipsis`, `alignment._indexing._Indexing._convert_iterable_of_slices` and 782 more.
- The time limit was reached before 9 functions: `sequence._substitution._vector_to_matrix`, `stats.composition._utils._adjust_pvalues`, `stats.distance._base.DistanceMatrix._normalize_input`, `stats.distance._base.PairwiseMatrix._init_data`, `stats.distance._base.PairwiseMatrix._normalize_input`, `stats.distance._base.PairwiseMatrix.data`, `stats.distance._base.SymmetricMatrix._init_data`, `stats.distance._base.SymmetricMatrix.condensed_form`, `stats.distance._base._build_results`.
- 20 functions are compiled with numba or similar and were not checked.

<sub>howwrong changes one result or one formula at a time, in memory, and runs the project's own tests. It shows what the tests would miss. It does not show that the code is right.</sub>
