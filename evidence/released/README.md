# What would the tests of released packages miss?

`howwrong check` on the newest releases of 6 research packages, with their own tests, on 30 December 2026. Each package got a time limit of 4 to 12 minutes on a machine with four processors.

| Package | Version | Passing tests | Minutes | Functions measured | A result 10% wrong would pass | Not reached in time |
|---|---|---:|---:|---:|---:|---:|
| [fluids](fluids.md) | 1.3.1 | 1,232 | 12 | 456 | 12 | 406 |
| [pvlib](pvlib.md) | 0.16.2 | 1,428 | 12 | 210 | 7 | 181 |
| [pyet](pyet.md) | 1.5.0 | 41 | 2 | 49 | 5 | 0 |
| [pythermalcomfort](pythermalcomfort.md) | 4.9.1 | 1,012 | 12 | 137 | 12 | 23 |
| [scikit-bio (part)](skbio.md) | 0.7.4 | 784 | 12 | 215 | 16 | 9 |
| [thermofeel](thermofeel.md) | 2.3.0 | 106 | 1 | 60 | 0 | 0 |
| **Together** | | | | **1,127** | **52** | |

A function is measured when a passing test runs it and it returns real numbers. Functions that no test runs are listed in the JSON files and are not part of the count.

**How to read this.** A line in these lists is not a mistake in a package. It says that a mistake of this size in this function would not be noticed by the tests that were run. Some of these functions are internal helpers, and some packages have more tests elsewhere, for example against data from the internet, which were left out.

## One example where it mattered

In pyet the check lists five functions whose results could double. The only test that runs all five checks that a table comes back. Two of the five, `fao_24` and `kimberly_penman`, differ from the published equations. [Pull request 111](https://github.com/pyet-org/pyet/pull/111) by another user, opened on 23 December 2026, corrects both. `pyet_year.py` takes a made-up year of weather, close to that of the Netherlands, and calculates it with the released code and with the published equations:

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

For a whole package, unpack its source archive from PyPI, change into the folder and run for example `howwrong check pyet --tests tests --budget 4m --mistakes 0`. scikit-bio is large, so only the tests of `diversity`, `stats.composition` and `stats.distance` were run.

pvlib was tested without its optional dependency numba and without the tests in `tests/iotools`, which load data from the internet. Where the last column is not 0, the package is large and the time limit came first.

**One file was rebuilt.** The archive of pythermalcomfort on PyPI does not contain the reference file that `test_jos3_class` reads. Without it the test cannot run and many parts of the JOS-3 model look unprotected although the project does test them. `make_jos3_reference.py` writes the file again from the released code.
