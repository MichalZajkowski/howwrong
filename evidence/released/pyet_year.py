"""How much do two functions of pyet 1.5.0 differ from the published equations over a year?

`howwrong check` lists five of 49 functions of pyet that could return twice the right value with every test green. An open pull request by another contributor (https://github.com/pyet-org/pyet/pull/111, 23 December 2026) corrects two of the five. This script repeats the comparison with a made-up year of weather close to that of the Netherlands.

Published equations: Jensen, Burman and Allen (1990), Evapotranspiration and Irrigation Water Requirements, ASCE Manual 70, as quoted in the pull request.
"""
import warnings
from importlib.metadata import version

import numpy as np
import pandas as pd
from pyet import combination, meteo_utils as mu, radiation
from pyet.rad_utils import calc_rad_net

warnings.filterwarnings("ignore")
days = pd.date_range("2018-01-01", "2018-12-31")
j = days.dayofyear.to_numpy()


def year(mean, swing, shift):
    return pd.Series(mean - swing * np.cos(2 * np.pi * (j - shift) / 365), index=days)


t, rs, rh, wind = year(10.5, 7.5, 20), year(10.2, 8.2, 0), year(80, -7, 20), year(3.4, -0.5, 10)  # degC, MJ/m2/d, %, m/s
tmax, tmin, lat, elevation = t + 4.5, t - 4.5, np.radians(52.1), 2.0
gamma, delta, lambd = mu.calc_psy(mu.calc_press(elevation)), mu.calc_vpc(t), mu.calc_lambda(t)

# FAO-24 radiation method: incoming solar radiation without albedo, wind squared in the last term
b = 1.066 - 0.13e-2 * rh + 0.045 * wind - 0.20e-3 * rh * wind - 0.315e-4 * rh**2 - 0.11e-2 * wind**2
fao24 = (-0.3 + b * delta / (delta + gamma) * rs / lambd).clip(lower=0)

# Kimberly-Penman 1982
net = calc_rad_net(t, None, rs, lat, None, None, tmax, tmin, None, None, rh, elevation)
es = (mu.calc_e0(tmax) + mu.calc_e0(tmin)) / 2
aw = 0.4 + 1.4 * np.exp(-(((j - 173) / 58) ** 2))
bw = 0.605 + 0.345 * np.exp(-(((j - 243) / 80) ** 2))
kimberly = ((delta * net + gamma * 6.43 * (aw + bw * wind) * es * (1 - rh / 100)) / (delta + gamma) / lambd).clip(lower=0)

print("pyet", version("pyet"))
for name, published, released in [("fao_24", fao24, radiation.fao_24(t, wind, rs, rh, elevation=elevation)), ("kimberly_penman", kimberly, combination.kimberly_penman(t, wind, rs=rs, elevation=elevation, lat=lat, tmax=tmax, tmin=tmin, rh=rh))]:
    print(f"{name}: released {released.sum():.0f} mm a year, published equation {published.sum():.0f} mm, difference {released.sum() / published.sum() - 1:+.0%}")
