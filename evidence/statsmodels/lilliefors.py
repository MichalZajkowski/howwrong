"""p-values of the Lilliefors test for 500 observations, by simulation, without statsmodels.

The tests of statsmodels 0.15.0 expect p = 0.64175 for the distance 0.025957 (normal data) and p = 0.72540 for
0.02763748 (exponential data). How often is the distance of a random sample larger than that?
"""
import numpy as np
from scipy.special import ndtr

N, SAMPLES, BLOCK = 500, 120_000, 2000
rng = np.random.default_rng(12692)
steps = np.arange(1, N + 1) / N


def distance(cdf):
    return np.maximum((steps - cdf).max(1), (cdf - (steps - 1 / N)).max(1))


normal = exponential = 0
for _ in range(SAMPLES // BLOCK):
    x = np.sort(rng.standard_normal((BLOCK, N)), 1)
    z = (x - x.mean(1, keepdims=True)) / x.std(1, ddof=1, keepdims=True)
    normal += (distance(ndtr(z)) > 0.025957).sum()
    y = np.sort(rng.standard_exponential((BLOCK, N)), 1)
    exponential += (distance(1 - np.exp(-y / y.mean(1, keepdims=True))) > 0.02763748).sum()
print(f"{SAMPLES} samples: normal data p = {normal / SAMPLES:.3f}, exponential data p = {exponential / SAMPLES:.3f} (+-0.003)")
