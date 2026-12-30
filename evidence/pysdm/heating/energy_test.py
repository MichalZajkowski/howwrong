"""Does test_energy_conservation compare thd with its value at the start, or with itself?

The test (tests/smoke_tests/parcel_b/arabas_and_shima_2017/test_conservation.py) keeps thd0 = env["thd"], runs, and compares thd0 with env["thd"].
Needs: pip install PySDM==3.2.0 PySDM-examples==3.2.0
"""
from PySDM_examples.featured.Arabas_and_Shima_2017.settings import Settings, setups
from PySDM_examples.featured.Arabas_and_Shima_2017.simulation import Simulation

s = setups[0]
simulation = Simulation(Settings(w_avg=s.w_avg, N_STP=s.N_STP, r_dry=s.r_dry, mass_of_dry_air=1, coord="WaterMassLogarithm"))
env = simulation.particulator.environment
thd0 = env["thd"]
print("thd at the start      ", thd0.to_ndarray()[0])
simulation.run()
print("thd0 after the run    ", thd0.to_ndarray()[0])
print("env thd after the run ", env["thd"].to_ndarray()[0])
print("the same object:", thd0 is env["thd"])
