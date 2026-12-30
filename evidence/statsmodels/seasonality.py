"""How often does the seasonality test of ThetaModel see a season in data without one?

The old formula is the one of statsmodels 0.15.0, the new one is Bartlett's variance as in pull request 12663.
The series are autoregressive, without any seasonal part. At a level of 10%, about 10% should be called seasonal.
"""
import numpy as np
import statsmodels
from statsmodels.tsa.forecasting.theta import ThetaModel

SERIES, PERIOD, LIMIT = 20000, 12, 2.705543454095404


def correlations(y, lags):
    y = y - y.mean(axis=1, keepdims=True)
    return np.stack([(y[:, k:] * y[:, : y.shape[1] - k]).sum(1) for k in range(lags + 1)], 1) / (y**2).sum(1, keepdims=True)


def released(series):
    model = ThetaModel(series, period=PERIOD, method="additive")
    model._test_seasonality()
    return model._has_seasonality


def autoregressive(phi, n, rng):
    e = rng.standard_normal((SERIES, n + 200))
    y = np.zeros_like(e)
    for t in range(1, n + 200):
        y[:, t] = phi * y[:, t - 1] + e[:, t]
    return y[:, 200:]


print("statsmodels", statsmodels.__version__)
for phi in (0.0, 0.5, 0.8):
    for n in (120, 480):
        y = autoregressive(phi, n, np.random.default_rng([12663, n, int(10 * phi)]))
        r = correlations(y, PERIOD)
        old = n * r[:, -1] ** 2 / (r[:, :-1] ** 2).sum(1) > LIMIT
        new = n * r[:, -1] ** 2 / (1 + 2 * (r[:, 1:-1] ** 2).sum(1)) > LIMIT
        same = np.array_equal(old[:200], [released(s) for s in y[:200]])
        print(f"phi {phi}, {n} values: old formula {old.mean():.1%}, Bartlett {new.mean():.1%}, released code agrees with the old formula: {same}")
