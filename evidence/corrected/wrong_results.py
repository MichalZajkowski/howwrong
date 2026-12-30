"""Thirteen results that PyLops and pvlib corrected between 4 November and 29 December 2026, one small example for each.
Every example compares what the installed package returns with the same quantity worked out in another way.

    pip install "pylops==2.8.0" "pvlib==0.16.1" numba statsmodels     # the releases before the corrections
    NUMBA_NUM_THREADS=4 python wrong_results.py                       # all, or:  python wrong_results.py 872 837
"""
import sys, warnings
import numpy as np
warnings.filterwarnings("ignore")


def pylops_895():
    "Converted-wave reflection (ps): coefficient of the S-wave contrast at 30 degrees, Vs/Vp = 0.5, against the formula of Aki and Richards"
    from pylops.avo.avo import ps
    k, i = 0.5, np.deg2rad(30.0); j = np.arcsin(k * np.sin(i))
    right = np.sin(i) / (2 * np.cos(j)) * (4 * (k * np.sin(i)) ** 2 - 4 * k * np.cos(i) * np.cos(j))
    return float(np.squeeze(ps(np.array([30.0]), np.array([k]))[1])), right


def pylops_872():
    "Trace of the 10 x 10 identity matrix, estimated with 'rayleigh' probes (mean of 200 estimates), against 10"
    from pylops import Identity
    np.random.seed(0)
    return float(np.mean([Identity(10).trace(neval=10, method="hutchinson", sampler="rayleigh") for _ in range(200)])), 10.0


def pylops_873():
    "cgls: r1norm, the norm of the residual y - Ax, against the norm calculated from the returned x"
    from pylops import MatrixMult
    from pylops.optimization.basic import cgls
    rng = np.random.default_rng(1); A = rng.normal(size=(20, 5)); y = rng.normal(size=20)
    out = cgls(MatrixMult(A), y, niter=3, tol=0)
    return float(out[3]), float(np.linalg.norm(y - A @ out[0]))


def pylops_851():
    "cgls with damping 5 and a starting model: first unknown, against the direct solution of the damped problem"
    from pylops import MatrixMult
    from pylops.optimization.basic import cgls
    rng = np.random.default_rng(1); A = rng.normal(size=(20, 5)); y = A @ np.ones(5)
    x = cgls(MatrixMult(A), y, x0=np.full(5, 10.0), niter=5, damp=5.0, tol=0)[0]
    return float(x[0]), float(np.linalg.solve(A.T @ A + 25 * np.eye(5), A.T @ y)[0])


def pylops_841():
    "Kirchhoff: angle at the source, in degrees, for a point 100 m deep and 100 m aside on a grid of 10 m by 5 m, against geometry"
    from pylops.waveeqprocessing.kirchhoff import Kirchhoff
    from pylops.utils.wavelets import ricker
    z, x, t = np.arange(41) * 5.0, np.arange(41) * 10.0, np.arange(200) * 0.004
    s, r = np.array([[100.0], [0.0]]), np.array([[300.0], [0.0]]); wav, _, wavc = ricker(t[:41], f0=20)
    kw = dict(z=z, x=x, t=t, srcs=s, recs=r, vel=2000.0, wav=wav, wavcenter=wavc, dynamic=True, engine="numpy")
    ana = Kirchhoff(mode="analytic", **kw)
    own = Kirchhoff(mode="byot", trav=(ana.trav_srcs, ana.trav_recs), amp=(ana.amp_srcs, ana.amp_recs), **kw)
    return float(np.abs(np.rad2deg(own.angle_srcs.reshape(41, 41, 1)[20, 20, 0]))), 45.0


def pylops_837():
    "NonStationaryConvolve1D: element (3, 4) of the dense matrix, against the operator applied to the fourth unit vector"
    from pylops.signalprocessing import NonStationaryConvolve1D
    hs = np.array([[1.0, 2.0, 5.0], [2.0, 1.0, 7.0]]); op = NonStationaryConvolve1D(dims=9, hs=hs, ih=(2, 6))
    e = np.zeros(9); e[4] = 1.0
    return float(np.asarray(op.todense())[3, 4]), float((op @ e)[3])


def pylops_818():
    "Convolve2D over axes (1, 0) with a filter of 1 x 3 samples: one value next to a spike, against scipy with the filter turned"
    from pylops.signalprocessing import Convolve2D
    from scipy.signal import convolve
    x = np.zeros((7, 7)); x[3, 3] = 1.0; h = np.array([[1.0, 2.0, 3.0]])
    y = (Convolve2D(dims=(7, 7), h=h, offset=(0, 1), axes=(1, 0)) @ x.ravel()).reshape(7, 7)
    return float(np.round(y[4, 3], 12)), float(convolve(x, h.T, mode="same", method="direct")[4, 3])


def pylops_886():
    "Interp with kind='sinc' along the default (last) axis, at a grid point where it has to return the input"
    from pylops.signalprocessing import Interp
    x = np.arange(25.0).reshape(5, 5); iava = np.array([1.0, 3.0])
    y = np.asarray(Interp((5, 5), iava, kind="sinc")[0] @ x)
    return float(y.ravel()[1]), float(x[:, [1, 3]].ravel()[1])


def pylops_893():
    "MatrixMult with a complex sparse matrix in LIL format: adjoint of [[1j]] applied to 1, imaginary part, against the conjugate transpose"
    from pylops import MatrixMult
    from scipy.sparse import lil_matrix
    op = MatrixMult(lil_matrix(np.array([[1j]])), dtype="complex128")
    return float(op.rmatvec(np.array([1.0 + 0j]))[0].imag), -1.0


def pylops_869():
    "NonStationaryConvolve2D compiled for four processors: smallest value away from the edges in 30 runs, for a filter of 31 x 31 ones on a field of ones (needs numba, and NUMBA_NUM_THREADS=4; the result changes from run to run)"
    from pylops.signalprocessing import NonStationaryConvolve2D
    n, m = 64, 600; op = NonStationaryConvolve2D(dims=(n, m), hs=np.ones((3, 3, 31, 31)), ihx=(10, 30, 50), ihz=(100, 300, 500), engine="numba")
    x = np.ones(n * m)
    return min(float(op.matvec(x).reshape(n, m)[16:48, 16:-16].min()) for _ in range(30)), 961.0


def pvlib_3069():
    "fit_desoto_sandia: band gap in eV, fitted to curves that were made with 1.121 eV (the module of the project's own test)"
    from pvlib import pvsystem
    from pvlib.ivtools.sdm import fit_desoto_sandia
    params = dict(I_L_ref=5.056, I_o_ref=1.01e-10, R_sh_ref=837.51, R_s=1.004, a_ref=2.3674, EgRef=1.121, dEgdT=-0.0002677)  # tests/ivtools/sdm/conftest.py
    specs = dict(alpha_sc=0.0025, beta_voc=-0.19659, cells_in_series=96)
    ee, tc = np.tile(np.arange(400.0, 1001.0, 100.0), 4), np.repeat([15.0, 25.0, 35.0, 45.0], 7)
    il, io, rs, rsh, a = pvsystem.calcparams_desoto(ee, tc, alpha_sc=specs["alpha_sc"], **params)
    kw = dict(photocurrent=il, saturation_current=io, resistance_series=rs, resistance_shunt=rsh, nNsVth=a)
    curves = pvsystem.singlediode(**kw).to_dict("series")
    v = np.linspace(0.0, curves["v_oc"], 300); i = pvsystem.i_from_v(voltage=v, **kw)
    curves.update(v=v.T, i=i.T, ee=ee, tc=tc)
    return float(fit_desoto_sandia(curves, specs)["EgRef"]), 1.121


def pvlib_2978():
    "clearsky.haurwitz: clear-sky irradiance in W/m2 for the whole number 85 degrees, against the published formula"
    import pandas as pd
    from pvlib.clearsky import haurwitz
    c = np.cos(np.deg2rad(85))
    return float(haurwitz(pd.Series([85]))["ghi"].iloc[0]), float(1098 * c * np.exp(-0.059 / c))


def pvlib_3028():
    "gti_dirint: direct irradiance in W/m2 in the evening, when the sun is behind the panel (there is no second route here, 159 is the value after the correction)"
    import pandas as pd
    from pvlib import irradiance
    t = pd.DatetimeIndex(["2014-06-24T06:15-0700", "2014-06-24T07:15-0700", "2014-06-24T07:45-0700", "2014-06-24T16:45-0700", "2014-06-24T17:30-0700", "2014-06-24T18:45-0700"])
    out = irradiance.gti_dirint(np.array([22, 204, 324, 342, 196, 17]), np.array([92, 78, 71, 66, 76, 94]), np.array([80, 68, 62, 57, 66, 82]), np.array([69, 76, 79, 279, 284, 292]), t, surface_tilt=30, surface_azimuth=180)
    return float(out["dni"].iloc[-1]), 159.0


if __name__ == "__main__":
    want = sys.argv[1:]
    for name, f in list(globals().items()):
        if name.startswith(("pylops_", "pvlib_")) and callable(f) and (not want or any(name.endswith(w) or name.startswith(w) for w in want)):
            try: got, right = f(); ok = abs(got - right) <= 0.005 * abs(right); print(f"{name:12} package {got:12.5g}   other way {right:12.5g}   {'same' if ok else 'DIFFERENT'}   {f.__doc__}")
            except Exception as e: print(f"{name:12} {type(e).__name__}: {str(e)[:200]}")
