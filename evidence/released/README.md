# What would the tests of released packages miss?

`howwrong check` on the newest releases of 6 research packages, with their own tests, on 30 December 2026. Each package got a time limit of 4 to 12 minutes on a machine with four processors.

| Package | Version | Passing tests | Minutes | Functions measured | A result 10% wrong would pass | Not reached in time |
|---|---|---:|---:|---:|---:|---:|
| [fluids](fluids.md) | 1.3.1 | 1,232 | 12 | 554 | 12 | 308 |
| [pvlib](pvlib.md) | 0.16.2 | 1,428 | 12 | 316 | 11 | 75 |
| [pyet](pyet.md) | 1.5.0 | 41 | 1 | 49 | 5 | 0 |
| [pythermalcomfort](pythermalcomfort.md) | 4.9.1 | 1,012 | 12 | 158 | 13 | 2 |
| [scikit-bio (part)](skbio.md) | 0.7.4 | 784 | 12 | 190 | 7 | 14 |
| [thermofeel](thermofeel.md) | 2.3.0 | 106 | 1 | 60 | 0 | 0 |
| **Together** | | | | **1,327** | **48** | |

A function is measured when a passing test runs it and it returns real numbers. Functions that no test runs are listed in the JSON files and are not part of the count.

**How to read this.** A line in these lists is not a mistake in a package. It says that a mistake of this size in this function would not be noticed by the tests that were run. Some of these functions are internal helpers, and some packages have more tests elsewhere, for example against data from the internet, which were left out.

**Measured later and not part of the count:** [MulensModel](mulensmodel.md) 3.12.0, a package for gravitational microlensing, with a time limit of 6 minutes. Of 205 functions, a test notices an error of 0.1% in 175, and 11 could return twice the right value. Two of the 11 were read by hand. `lens_eccentricity` is tested only where the result is 0, also in the test that is meant for an eccentric orbit. `UniformCausticSampling.jacobian` is run only by a test of the shape of an array. Another one, `calculate_chi2_gradient`, is on the list because the tests read the stored gradient and not the returned one. This says nothing about whether the results are right.

## One example where it mattered

In pyet the check lists five functions whose results could double. The only test that runs all five checks that a table comes back. Two of the five, `fao_24` and `kimberly_penman`, differ from the published equations. [Pull request 111](https://github.com/pyet-org/pyet/pull/111) by another user, opened on 23 December 2026, corrects both, and `penman` too. `pyet_year.py` takes a made-up year of weather, close to that of the Netherlands, and calculates it with the released code and with the published equations:

| Function | pyet 1.5.0 | Published equation | Difference |
|---|---:|---:|---:|
| `fao_24` | 493 mm | 664 mm | -26% |
| `kimberly_penman` | 579 mm | 880 mm | -34% |

The figures in the pull request use measured weather and other settings and are therefore not the same, but they point the same way.

## Repeat it

```
python -m pip install pyet==1.5.0 pandas pytest
python pyet_year.py
```

For a whole package, unpack its source archive from PyPI, change into the folder and run for example `howwrong check pyet --tests tests --budget 4m --mistakes 0`. scikit-bio is large, so only the functions of `skbio.diversity`, `skbio.stats.composition` and `skbio.stats.distance` were checked, with the tests of these three parts (`--only skbio.diversity skbio.stats.composition skbio.stats.distance`).

pvlib was tested without its optional dependency numba and without the tests in `tests/iotools`, which load data from the internet. Where the last column is not 0, the package is large and the time limit came first.

One later change made the search for tests that repeat a formula faster. We compared both versions on 62 test files of five of these packages and found the same lists.

Another change on 30 December 2026 stopped counting the minus of a negative power as an operation, and left out units in decorators and type hints. On the tests of six packages (3,283 tests) two matches are gone, both in fluids (`dP_demister_wet_ElDessouky` and `separation_demister_ElDessouky`), because only one operation agreed. The pages here still list them.

**One file was rebuilt.** The archive of pythermalcomfort on PyPI does not contain the reference file that `test_jos3_class` reads. Without it the test cannot run and many parts of the JOS-3 model look unprotected although the project does test them. `make_jos3_reference.py` writes the file again from the released code.
