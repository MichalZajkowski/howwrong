"""How much water condenses in a rising parcel of air? Hydrostatic balance and the first law for dry air, without any code of PySDM.

The two cases are the ones of PySDM's examples after Kreidenweis et al. (2003) and after Abade and Albuquerque (2024). Compare with two_examples.py.
Needs: pip install numpy scipy
"""
import numpy as np
from scipy.integrate import solve_ivp

Rd, eps, c_pd = 287.04, 0.62195, 1005.0
lv = lambda T: 2.501e6 - 2368 * (T - 273.15)
saturation = {
    "Murphy and Koop 2005": lambda T: np.exp(54.842763 - 6763.22 / T - 4.210 * np.log(T) + 0.000367 * T + np.tanh(0.0415 * (T - 218.8)) * (53.878 - 1331.22 / T - 9.44523 * np.log(T) + 0.014025 * T)),
    "Bolton 1980": lambda T: 611.2 * np.exp(17.67 * (T - 273.15) / (T - 29.65)),
}


def rise(height, T0, p0, total, es, g):
    """Vapour in the parcel at this height, as a mixing ratio."""
    q = lambda T, p: eps * es(T) / (p - es(T))

    def slope(z, y):
        T, p = y
        rho_d = p / (Rd * T) * eps / (eps + min(q(T, p), total))
        dp = -g * rho_d * (1 + total)
        dT = Rd * T / (c_pd * p) * dp
        if q(T, p) < total:  # saturated: the vapour follows the saturation curve and warms the air
            by_T, by_p = (q(T + 0.01, p) - q(T - 0.01, p)) / 0.02, (q(T, p + 1) - q(T, p - 1)) / 2
            dT = (dT - lv(T) / c_pd * by_p * dp) / (1 + lv(T) / c_pd * by_T)
        return dT, dp

    T, p = solve_ivp(slope, (0, height), (T0, p0), rtol=1e-8, atol=1e-8, max_step=10).y[:, -1]
    return min(q(T, p), total)


for name, es in saturation.items():
    total = eps * 0.95 * es(285.2) / (95000 - 0.95 * es(285.2))
    for g in (9.81, 10):
        print(f"Kreidenweis et al., 1300 m above the start, g = {g}: {1e3 * (total - rise(1300, 285.2, 95000, total, es, g)):.2f} g/kg of liquid water ({name})")
    for height in (3013, 3100):
        print(f"Abade and Albuquerque, {height} m: {1e3 * rise(height, 268.926, 1e5, 1.5e-3, es, 9.81):.3f} g/kg of vapour ({name})")
