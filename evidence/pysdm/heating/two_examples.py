"""The same two parcels in PySDM's own examples. Compare with adiabat.py, which uses no code of PySDM.

python two_examples.py                 as released
python two_examples.py corrected       with the corrected heating formula
Needs: pip install PySDM==3.2.0 PySDM-examples==3.2.0       Two to three minutes.
"""
import sys

import PySDM_examples.featured.Kreidenweis_et_al_2003 as kreidenweis
import PySDM_examples.sandbox.Abade_and_Albuquerque_2024 as abade
from PySDM import Formulae, physics
from PySDM.backends import CPU

if "corrected" in sys.argv:
    def dthd_dt(const, rhod, thd, T, d_water_vapour_mixing_ratio__dt, lv):
        return -lv * d_water_vapour_mixing_ratio__dt / const.c_pd / T * thd
    physics.state_variable_triplet.LibcloudphPlusPlus.dthd_dt = staticmethod(dthd_dt)

formulae = Formulae(particle_shape_and_density="MixedPhaseSpheres", diffusion_coordinate="WaterMassLogarithm")
for updraft, expected in ((3.6, 0.45), (0.4, 0.42)):
    settings = abade.Settings(backend=CPU(formulae=formulae), n_sd=1, timestep=1.0, updraft=updraft, inp_frac=0.5,
                              enable_immersion_freezing=False, enable_vapour_deposition_on_ice=False)
    out = abade.Simulation(settings).run(nt=int(3000 / updraft), steps_per_output_interval=int(100 / updraft))
    print(f"Abade and Albuquerque, {out['height'][-1]:.0f} m: {1e3 * out['vapour'][-1]:.3f} g/kg of vapour, the test expects {expected}", flush=True)

original = kreidenweis.settings.Formulae
for g in (9.80665, 10):  # the example itself uses 10
    kreidenweis.settings.Formulae = lambda **options: original(**{**options, "constants": {"g_std": g}})
    out = kreidenweis.Simulation(kreidenweis.Settings(n_sd=10, dt=1, n_substep=5)).run()
    print(f"Kreidenweis et al., 1300 m above the start, g = {g}: {out['liquid water mixing ratio'][-1]:.2f} g/kg of liquid water, the paper has 2.17", flush=True)
