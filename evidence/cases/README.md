# Three mistakes that green tests confirmed

These scripts repeat numbers that the proposal quotes. The first two mistakes were found and reported by other people. For the third we found no public report on 29 December 2026.

**pythermalcomfort.** The heat stress index UTCI needs ln(T) in the formula for the vapour pressure. The code used `log1p`, which is ln(1 + T). The project fixed it in version 4.4.3 and explained it in its [changelog](https://pypi.org/project/pythermalcomfort/4.4.3/) ([issue 372](https://github.com/pythermalcomfort/pythermalcomfort/issues/372)). The tests of 4.4.2 expected the slightly wrong values and were updated together with the code.

```
python history.py pythermalcomfort "2\.7150305 \* (np|math)\.log1p"
    124 releases on PyPI, the line occurs in 112
    first 0.3.0 (2020-02-13), last 4.4.2 (2026-08-18)

python utci.py
    40 degC, 80% | 61.27 | 60.57 | +0.70
```

**MetPy.** `water_latent_heat_melting` subtracts a term that its own description adds. The test in the package expects the value that the code returns. A user reported it in October 2026 ([issue 4182](https://github.com/Unidata/MetPy/issues/4182)).

```
python history.py MetPy "\(mpconsts\.nounit\.Lf\s+- \(mpconsts\.nounit\.Cp_l - mpconsts\.nounit\.Cp_i\)"
    43 releases on PyPI, the line occurs in 2
    first 1.7.0 (2025-04-30), last 1.7.1 (2025-08-29), which is the newest release

python metpy_melting.py
    -15 degC | 301,738 | 365,662 | +21%
```

**HydroErr.** The option `replace_inf` does nothing unless `replace_nan` is given too: the part for infinite values asks for the wrong option. The descriptions of the metrics promise the replacement. The models came across this in [`../pilot2`](../pilot2).

```
python history.py HydroErr "isinf[^\n]*:\s+if replace_nan is not None"
    10 releases on PyPI, the line occurs in 10
    first 1.0 (2018-08-27), last 2.1.0 (2026-12-03), which is the newest release

python hydroerr_option.py
    replace_inf=0.0 alone                 0.7   the row was removed
    replace_nan=0.0 and replace_inf=0.0   0.4   the value was replaced
```

`history.py` downloads every release of a package into the folder `releases`, about 15 MB for each of the first two packages. `utci.py` needs the dependencies of pythermalcomfort, `metpy_melting.py` needs MetPy 1.7.1, `hydroerr_option.py` needs HydroErr 2.1.0, `pylops_checks.py` needs PyLops 2.9.0.

## Three checks that an operator with twice the right value passes

PyLops asks AI agents for good tests of every new operator. Its template for them (2.9.0, `.claude/skills/newop/reference/test_template.py`) has a dot test, a comparison with `Op.todense() @ x` and an inversion. Unless an operator brings its own `todense`, this matrix is calculated by the same operator, so all three checks compare the operator with itself. This is a remark about the template. The released operator in the script is right.

```
python pylops_checks.py
    twice the right value
      dot test                     passes
      Op.todense() @ x             passes
      inversion                    passes
      running sum from NumPy       FAILS
```

## The demo package with mutmut

General mutation testing answers another question. On `examples/heat`, mutmut 3.10.0 makes 18 changes in the code and the tests notice 15 of them. The same tests let `vapour_pressure` return twice the right value.

```
cd examples/heat
python -m pip install mutmut==3.10.0
printf "[mutmut]\npaths_to_mutate=heat/\ntests_dir=tests/\n" > setup.cfg
mutmut run
```
