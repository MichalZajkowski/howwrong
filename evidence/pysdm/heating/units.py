"""The units of dthd_dt, with PySDM's own check of units. Needs: pip install PySDM==3.2.0 pint"""
from PySDM import Formulae
from PySDM.physics import constants_defaults
from PySDM.physics.dimensional_analysis import DimensionalAnalysis

with DimensionalAnalysis():
    si, f = constants_defaults.si, Formulae()
    rate = f.state_variable_triplet.dthd_dt(rhod=1.1 * si.kg / si.m**3, thd=290 * si.K, T=280 * si.K,
                                            d_water_vapour_mixing_ratio__dt=-1e-6 / si.s, lv=2.5e6 * si.J / si.kg)
    print("dthd_dt returns  ", rate.to_base_units().units)
    print("the solver needs ", (1 * si.K / si.s).to_base_units().units)
