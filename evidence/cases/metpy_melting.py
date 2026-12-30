"""The latent heat of melting in MetPy against the formula in its own description, L = L_f + (c_pl - c_pi) (T - T_0)."""
import warnings
from importlib.metadata import version

import metpy.calc as mpcalc
from metpy.constants import nounit as c
from metpy.units import units

warnings.filterwarnings("ignore")
print("MetPy", version("metpy"))
print("temperature | formula in the description, J/kg | code, J/kg | difference")
for celsius in (-40, -30, -20, -15, -10, 0, 10):
    kelvin = celsius + 273.15
    described = c.Lf + (c.Cp_l - c.Cp_i) * (kelvin - c.T0)
    code = float(mpcalc.water_latent_heat_melting(kelvin * units.K).m)
    print(f"{celsius} degC | {described:,.0f} | {code:,.0f} | {code / described - 1:+.0%}")
