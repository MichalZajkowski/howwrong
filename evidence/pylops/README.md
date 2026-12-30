# What a dot test and an inversion cannot see

PyLops tests its operators with care: `AGENTS.md` asks for a dot test in every operator test and, where an operator can be inverted, for an inversion check. A dot test compares the forward with the adjoint. An inversion undoes the forward with the same operator. So neither notices an operator whose forward and adjoint are wrong by the same factor, for example because a sampling interval was left out in both.

**What we did.** On PyLops 2.9.0 (from PyPI, 30 December 2026) we made one operator at a time return twice the right value, forward and adjoint, in memory, and ran the project's own tests that use it.

| Operators with their own forward and adjoint | 74 |
|---|---:|
| a test fails | 51 |
| **every test stays green** | **12** |
| doubling has no effect (the result is zero) | 1 |
| no passing test uses both directions here | 10 |

## Operators that could return twice the right value

| Operator | Tests that use it | One of the tests in which the doubled result was used |
|---|---:|---|
| `pylops.basicoperators.laplacian.Laplacian` | 66 | `test_Laplacian[float32-par0]` |
| `pylops.basicoperators.regression.Regression` | 32 | `test_LinearRegression[float64-par0]` |
| `pylops.basicoperators.symmetrize.Symmetrize` | 52 | `test_Symmetrize1D[par0]` |
| `pylops.medical.mri.MRI2D` | 48 | `test_MRI2D_mask_array[complex128-par0]` |
| `pylops.signalprocessing.chirpradon2d.ChirpRadon2D` | 4 | `test_ChirpRadon2D[float32-par0]` |
| `pylops.signalprocessing.chirpradon3d.ChirpRadon3D` | 8 | `test_ChirpRadon3D[float32-par0]` |
| `pylops.signalprocessing.nonstatconvolve1d.NonStationaryFilters1D` | 2 | `test_NonStationaryFilters1D[float32-par0]` |
| `pylops.signalprocessing.nonstatconvolve2d.NonStationaryFilters2D` | 2 | `test_NonStationaryFilters2D[float32-par0]` |
| `pylops.signalprocessing.pwd2d.PWSprayer2D` | 8 | `test_PWSmoother2D[float32-par0]` |
| `pylops.waveeqprocessing.kirchhoff.Kirchhoff` | 18 | `test_kirchhoff2d[float32-par0]` |
| `pylops.signalprocessing.convolve1d._Convolve1Dlong` | 180 | `test_Convolve1D_1d[long-None-complex128-par0]` |
| `pylops.waveeqprocessing.oneway._PhaseShift` | 30 | `test_Deghosting_2dsignal[par0]` |

**How to read this.** No line here is a mistake in PyLops. It says that such a mistake would not be noticed by the tests. One test with a value from outside, such as a small case worked out by hand, closes each gap. Names with an underscore are internal: users reach them through another function.

**Two tests compare zeros with zeros.** We read the tests of the operators above by hand. Most have one or both of the two checks and compare no result with a value from outside. `test_ChirpRadon2D` and `test_ChirpRadon3D` do compare a result with the input, but the input is zero everywhere: the time axis ends at 0.04 s and the event starts at 0.1 s (`zero_input.py`). This has been so since the tests were written in October 2020 ([pull request 178](https://github.com/PyLops/pylops/pull/178)), and it was still so in the development version on 30 December 2026. With an event inside the window and the same sizes, the inverse does not come back to the input, so the sizes or the slopes would have to change too.

**The template for agents has the same gap.** See [`../cases/pylops_checks.py`](../cases/pylops_checks.py): an operator with twice the right value passes all three checks of the test template that PyLops gives to AI agents.

## Limits

- 4,939 tests passed before any change. Optional libraries such as PyTorch, JAX, CuPy, PyFFTW, ASTRA and Devito were not installed, so tests that need them were left out, and some operators in the last line of the first table are covered only by those tests.
- Helpers in `pylops.linearoperator`, which combine other operators, are listed in `result.json` and not counted here.
- Only one factor was tried, 2. An error that changes the shape of a result can still be found by a dot test.

## Repeat it

```
python -m pip install pylops==2.9.0 pytest scipy pywavelets
python -m pip download pylops==2.9.0 --no-binary :all: --no-deps     # then unpack the archive
python double_both.py pylops-2.9.0
```

`both_plugin.py` is the pytest plugin that doubles the operator, `result.json` holds every answer.
