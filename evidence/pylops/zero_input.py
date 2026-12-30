"""The input of test_ChirpRadon2D and test_ChirpRadon3D in PyLops 2.9.0 is zero everywhere.

Same numbers as in `pytests/test_chirpradon.py`. The time axis ends at 0.04 s, the event starts at 0.1 s.

    python -m pip install pylops==2.9.0
    python zero_input.py
"""
import numpy as np
from pylops.utils.seismicevents import linear2d, linear3d, makeaxis
from pylops.utils.wavelets import ricker

for nhx, nhy in ((21, 13), (20, 10)):
    axes = {"ot": 0, "dt": 0.004, "nt": 11, "ox": nhx * 10 / 2, "dx": 10, "nx": nhx, "oy": nhy * 10 / 2, "dy": 10, "ny": nhy, "f0": 40}
    t, _, x, y = makeaxis(axes)
    wavelet = ricker(t[:41], f0=40)[0]
    flat = linear2d(x, t, 1500.0, [0.1], [20], [1.0], wavelet)[1]
    cube = linear3d(y, x, t, 1500.0, [0.1], [20], [0], [1.0], wavelet)[1]
    print(f"last time {t[-1]:.2f} s: largest value of the input {np.abs(flat).max()} in 2D and {np.abs(cube).max()} in 3D")
