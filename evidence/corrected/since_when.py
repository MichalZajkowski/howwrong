"""The same examples on old releases: the last one before the mistake and the first one with it (older names of functions and arguments).
Run with Python 3.9, numpy 1.21.6, scipy 1.7.3, pandas 1.3.5, in the folder of the unpacked release:  python since_when.py 873"""
import sys, warnings
import numpy as np
warnings.filterwarnings("ignore")
import wrong_results as W


def cgls():
    try: from pylops.optimization.solver import cgls as f
    except ImportError: from pylops.optimization.basic import cgls as f
    return f


def pylops_873():
    from pylops import MatrixMult
    rng = np.random.default_rng(1); A = rng.normal(size=(20, 5)); y = rng.normal(size=20)
    out = cgls()(MatrixMult(A), y, np.zeros(5), niter=3, tol=0)
    return float(out[3]), float(np.linalg.norm(y - A @ out[0]))


def pylops_851():
    from pylops import MatrixMult
    rng = np.random.default_rng(1); A = rng.normal(size=(20, 5)); y = A @ np.ones(5)
    x = cgls()(MatrixMult(A), y, np.full(5, 10.0), niter=5, damp=5.0, tol=0)[0]
    return float(x[0]), float(np.linalg.solve(A.T @ A + 25 * np.eye(5), A.T @ y)[0])


def pylops_872():
    from pylops import Identity
    from pylops.utils.estimators import trace_hutchinson
    np.random.seed(0)
    return float(np.mean([trace_hutchinson(Identity(10), neval=10, sampler="rayleigh") for _ in range(200)])), 10.0


def pylops_818():
    from pylops.signalprocessing import Convolve2D
    from scipy.signal import convolve
    x = np.zeros((7, 7)); x[3, 3] = 1.0; h = np.array([[1.0, 2.0, 3.0]])
    y = (Convolve2D((7, 7), h, offset=(0, 1), axes=(1, 0)) * x.ravel()).reshape(7, 7)
    return float(np.round(y[4, 3], 12)), float(convolve(x, h.T, mode="same", method="direct")[4, 3])


def pylops_886():
    from pylops.signalprocessing import Interp
    x = np.arange(25.0).reshape(5, 5); iava = np.array([1.0, 3.0])
    try: y = np.asarray(Interp((5, 5), iava, kind="sinc")[0] * x.ravel())
    except Exception:  # version 1: number of samples first, direction 0 by default; asked for the last direction
        y = np.asarray(Interp(25, iava, dims=(5, 5), dir=1, kind="sinc")[0] * x.ravel())
    return float(y.ravel()[1]), 3.0


def pylops_841():  # in version 2.0.0 the angles are kept only for traveltimes that the operator calculates itself
    from pylops.waveeqprocessing.kirchhoff import Kirchhoff
    from pylops.utils.wavelets import ricker
    z, x, t = np.arange(41) * 5.0, np.arange(41) * 10.0, np.arange(200) * 0.004
    s, r = np.array([[100.0], [0.0]]), np.array([[300.0], [0.0]]); wav, _, wavc = ricker(t[:41], f0=20)
    op = Kirchhoff(mode="analytic", z=z, x=x, t=t, srcs=s, recs=r, vel=2000.0, wav=wav, wavcenter=wavc, dynamic=True, engine="numpy")
    return float(np.abs(np.rad2deg(np.asarray(op.angle_srcs).reshape(41, 41, 1)[20, 20, 0]))), 45.0


def pvlib_3069():
    import pvlib.ivtools.sdm as sdm
    return W.pvlib_3069()


for a in sys.argv[1:]:
    f = next((v for k, v in {**vars(W), **globals()}.items() if callable(v) and k.endswith("_" + a)), None)
    try: got, right = f(); print(a, f"package {got:.5g}, other way {right:.5g}:", "same" if abs(got - right) <= 0.005 * abs(right) else "DIFFERENT")
    except Exception as e: print(a, type(e).__name__, str(e)[:160])
