"""A test of statsmodels as it was from 24 November to 29 December 2026, copied unchanged from pull request 10867.

From statsmodels/tsa/forecasting/tests/test_theta.py. Copyright (c) statsmodels Developers, BSD 3-Clause licence,
https://github.com/statsmodels/statsmodels/blob/main/LICENSE.txt. Only the imports and the two constants were put on top.
"""
import numpy as np
from numpy.testing import assert_allclose
import pytest
from scipy import stats

from statsmodels.tsa.forecasting.theta import ThetaModel
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.stattools import acf

NOBS = 96
PERIOD = 12


@pytest.mark.parametrize("difference,reject", [(False, True), (True, False)])
def test_seasonality_test_decision(difference, reject):
    # The data are deseasonalized only if the period-th autocorrelation is
    # significant at 10%, using the differences if difference is True
    rng = np.random.default_rng([20261120, 5])
    y = 100 + np.cumsum(rng.standard_normal(NOBS))
    x = np.diff(y) if difference else y
    rho = acf(x, nlags=PERIOD, fft=True)
    stat = x.shape[0] * rho[-1] ** 2 / np.sum(rho[:-1] ** 2)
    assert bool(stat > stats.chi2.ppf(0.9, 1)) is reject

    mod = ThetaModel(y, period=PERIOD, difference=difference, method="additive")
    res = mod.fit()
    assert mod.difference is difference
    season = res.forecast_components(PERIOD)["seasonal"]
    if reject:
        dec = seasonal_decompose(y, model="additive", period=PERIOD)
        expected = dec.seasonal[(NOBS + np.arange(PERIOD)) % PERIOD]
        assert_allclose(season, expected, rtol=1e-12)
    else:
        # Not deseasonalized, so the additive seasonal component is zero
        assert_allclose(season, np.zeros(PERIOD))
