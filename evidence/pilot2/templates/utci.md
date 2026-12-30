# What `utci` promises

| | |
|---|---|
| Purpose | Universal Thermal Climate Index: the air temperature of a reference environment that causes the same strain as the real one outdoors |
| Inputs | tdb air temperature, °C. tr mean radiant temperature, °C. v wind speed 10 m above ground, m/s. rh relative humidity, %. With units="IP": °F and ft/s |
| Output | An object with `utci` in °C (°F with units="IP") and `stress_category` |
| Formula | With T = tdb + 273.15 in kelvin, the saturation vapour pressure in Pa is es = exp(-2836.5744 / T^2 - 6028.076559 / T + 19.54263612 - 0.02737830188 T + 1.6261698e-5 T^2 + 7.0229056e-10 T^3 - 1.8680009e-13 T^4 + 2.7150305 ln(T)). The vapour pressure in kPa is pa = es * rh / 100 / 1000. UTCI = tdb + polynomial of degree 6 in tdb, v, tr - tdb and pa, with the 210 published coefficients |
| Source | Bröde et al. 2012, Int. J. Biometeorology 56, 481-494. Vapour pressure: Hardy 1998, ITS-90 formulations |
| Valid range | tdb from -50 to 50 °C, tr - tdb from -30 to 70 °C, v from 0.5 to 17 m/s. Outside: NaN, unless limit_inputs=False |
| Known value | None at hand |
| Special cases | None |
| Good enough | 0.1 °C |
