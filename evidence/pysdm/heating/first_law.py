"""A parcel of air rises 1 km and a cloud forms. How much does the dry potential temperature rise, and how much should it?

PySDM's own parcel, condensation and constants, against d(theta) = -(theta / T) (l_v / c_pd) d(q_v), which follows from equation A13 of the
libcloudph++ 1.0 paper (https://doi.org/10.5194/gmd-8-1677-2015), integrated along the same path.
Needs: pip install PySDM==3.2.0       To see the corrected version: python first_law.py corrected
"""
import sys

import numpy as np
from PySDM import Formulae, Particulator, physics
from PySDM.backends import CPU
from PySDM.dynamics import AmbientThermodynamics, Condensation
from PySDM.environments import Parcel
from PySDM.physics import si

if "corrected" in sys.argv:
    def dthd_dt(const, rhod, thd, T, d_water_vapour_mixing_ratio__dt, lv):
        return -lv * d_water_vapour_mixing_ratio__dt / const.c_pd / T * thd
    physics.state_variable_triplet.LibcloudphPlusPlus.dthd_dt = staticmethod(dthd_dt)

f = Formulae()
c = f.constants
for p0, T0 in ((1000 * si.hPa, 293 * si.K), (700 * si.hPa, 273 * si.K), (400 * si.hPa, 245 * si.K)):
    pv0 = 0.99 * f.saturation_vapour_pressure.pvs_water(T0)
    env = Parcel(dt=1 * si.s, mass_of_dry_air=1e3 * si.kg, p0=p0, initial_water_vapour_mixing_ratio=c.eps * pv0 / (p0 - pv0),
                 w=1 * si.m / si.s, T0=T0, backend=CPU(formulae=f))
    attributes = env.init_attributes(n_in_dv=np.array([2e11]), kappa=0.5, r_dry=np.array([50 * si.nm]))
    parcel = Particulator(n_sd=1, environment=env, dynamics=(AmbientThermodynamics(), Condensation()), attributes=attributes)
    now = lambda name: float(parcel.environment[name][0])
    theta0, q0, theta = now("thd"), now("water_vapour_mixing_ratio"), now("thd")
    for _ in range(1000):
        q, T = now("water_vapour_mixing_ratio"), now("T")
        parcel.advance(n_steps=1)
        T = (T + now("T")) / 2
        theta -= theta / T * f.latent_heat_vapourisation.lv(T) / c.c_pd * (now("water_vapour_mixing_ratio") - q)
    print(f"from {p0 / si.hPa:4.0f} hPa: {1e3 * (q0 - now('water_vapour_mixing_ratio')):.2f} g/kg condensed, thd rose by {now('thd') - theta0:.2f} K, "
          f"should be {theta - theta0:.2f} K, ratio {(now('thd') - theta0) / (theta - theta0):.2f}, temperature at the top {now('T'):.2f} K")
