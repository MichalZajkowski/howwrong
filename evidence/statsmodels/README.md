# statsmodels: a careful project, and still a test that repeated the code

Everything below is public on GitHub and was read on 30 December 2026. This page is not a criticism. statsmodels describes its changes so openly that others can learn from them, and its maintainers corrected all of this themselves.

## The pace

| Merged pull requests | Number |
|---|---:|
| [1 to 29 December 2025](https://github.com/statsmodels/statsmodels/pulls?q=is%3Apr+is%3Amerged+merged%3A2025-12-01..2025-12-29) | 7 |
| [1 to 29 December 2026](https://github.com/statsmodels/statsmodels/pulls?q=is%3Apr+is%3Amerged+merged%3A2026-12-01..2026-12-29) | 1,306 |
| [of these, with "Claude Code" in the text](https://github.com/statsmodels/statsmodels/pulls?q=is%3Apr+is%3Amerged+merged%3A2026-12-01..2026-12-29+%22Claude+Code%22) | 1,248 |

The [AI policy](https://www.statsmodels.org/devel/dev/ai-policy.html) of the project names the risk: "a common failure mode is tests that merely restate the implementation (and so would pass even if the implementation is wrong) rather than testing against an independent expectation."

## One test from start to end

**24 November 2026.** [Pull request 10867](https://github.com/statsmodels/statsmodels/pull/10867) is merged. It closes gaps in the tests and names Claude Code as the tool. It says "Every new assertion is checked against an independent reference" and "Mutation check: 17 single-line changes to the covered code, each caught by a new test."

One of the new tests asks when `ThetaModel` takes data for seasonal. The code and the test calculate the same number:

```python
stat = nobs * rho[-1] ** 2 / np.sum(rho[:-1] ** 2)           # the code
stat = x.shape[0] * rho[-1] ** 2 / np.sum(rho[:-1] ** 2)     # the test
```

`rho[0]` is 1, so the lower part is 1 + Σr². Bartlett's formula for the variance has 1 + 2Σr².

**29 December 2026.** [Pull request 12663](https://github.com/statsmodels/statsmodels/pull/12663) corrects the code. In its simulation "false positives fell from 18% to 11%, close to the expected 10%". It says that the test "had copied the old formula", and a maintainer writes in the review that the test "recomputes the statistic with the same formula as the code, so it cannot catch a wrong formula; comparing it with fixed values would fix that." The new tests have fixed values.

**Why the mutation check looked good.** When somebody changes the formula in the code, it no longer agrees with the copy in the test, and the test fails. So the copy catches every change and still cannot say whether the formula is right.

`seasonality.py` repeats the comparison with the released code of statsmodels 0.15.0, on 20,000 series without any season. About 10% should be called seasonal:

| Series | Old formula | Bartlett's formula |
|---|---:|---:|
| independent values, 480 long | 8.9% | 8.5% |
| autoregressive, φ = 0.5, 480 long | 12.8% | 8.8% |
| autoregressive, φ = 0.8, 480 long | 22.9% | 11.5% |

## What `howwrong` says about this test

`test_theta_decision.py` is the old test, unchanged. The check names it and the method whose formula it repeats, in 10 to 12 seconds on a machine with four processors (21 seconds the first time after the installation):

```
howwrong check statsmodels --only statsmodels.tsa.forecasting.theta --tests test_theta_decision.py --mistakes 0
```

| Test | Function |
|---|---|
| `test_seasonality_test_decision` | `tsa.forecasting.theta.ThetaModel._test_seasonality` |

**The check was extended for this, after we had seen the case.** Until 30 December 2026 it compared a test only with functions that the test names. This formula sits in a private method that returns nothing, and the test names only its class. Now a test is also compared with such methods of the classes that it uses, if at least four operations agree. On the tests of six other packages (3,283 tests) every earlier match stayed the same and two were added.

It also names `forecast_components` for this test, because both take a position in the season with `(n + arange(period)) % period`. That is no danger here. A person has to look at each line.

## Five of 60 bug fixes

Of the 125 newest merged pull requests (12552 to 12692, opened from 25 to 29 December 2026), 60 have BUG in the title. Their descriptions were read for what they say about tests. In five, an old test had expected a wrong number or repeated a wrong formula:

| Pull request | In its own words |
|---|---|
| [12692](https://github.com/statsmodels/statsmodels/pull/12692), Lilliefors test for normal data | "Three p-values in the existing tests at 500 observations contained the error and are replaced by simulated values." |
| [12689](https://github.com/statsmodels/statsmodels/pull/12689), variances of seasonal parts | "test_components used the same sum of variances for its expected values, and is corrected." |
| [12663](https://github.com/statsmodels/statsmodels/pull/12663), season in ThetaModel | the case above |
| [12645](https://github.com/statsmodels/statsmodels/pull/12645), invertible models | "One existing test asserted the sign of maeigenvalues and is changed." |
| [12629](https://github.com/statsmodels/statsmodels/pull/12629), conditional logit | "Two regression tests had the wrong standard errors as expected values" |

The first one was checked here: for the two distances in the tests of version 0.15.0, `lilliefors.py` finds p = 0.59 and 0.68 by simulation, where the tests expect 0.642 and 0.725. The corrected tests have 0.586 and 0.679.

## They already look for such tests

[Pull request 12569](https://github.com/statsmodels/statsmodels/pull/12569) of 25 December 2026 is called "Make tests that asserted nothing or could not fail check their results". In [12628](https://github.com/statsmodels/statsmodels/pull/12628), [12636](https://github.com/statsmodels/statsmodels/pull/12636) and [12644](https://github.com/statsmodels/statsmodels/pull/12644) the author reports that a line of the code or the expected value was changed on purpose, with Claude Code, to see whether a test fails. The first part of the check does this for every function.

## How large an error would its tests miss?

`howwrong check` on eight modules of `statsmodels.stats` in version 0.15.0, each with the test files that belong to it (`modules.json`): power, oneway, meta_analysis, weightstats, effect_size, multivariate, inter_rater and contingency_tables.

| Smallest error in the result that a test notices | Functions |
|---|---:|
| 0.1% | 132 |
| 1% | 1 |
| 10% | 5 |
| none, even twice the right value passes | 5 |

These are good tests. Of the five in the last line, three build tables, one is a helper that solves for the power, and one, `StratifiedTable.riskratio_pooled`, is a result for users. The list says what the tests would miss, not that a result is wrong. And it shows why the size of the error is only half of the question: the copied formula above would not appear in it.

## Repeat it

```
python -m pip install statsmodels==0.15.0 pytest "howwrong @ git+https://github.com/MichalZajkowski/howwrong"
python seasonality.py
python lilliefors.py
howwrong check statsmodels --only statsmodels.tsa.forecasting.theta --tests test_theta_decision.py --mistakes 0
```
