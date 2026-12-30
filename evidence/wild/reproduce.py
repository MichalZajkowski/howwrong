"""Prints, for every confirmed disagreement, what the package's own description says and what its newest release returns.

    python -m venv venv && venv/bin/pip install -r requirements.txt && venv/bin/python reproduce.py

No AI model is involved. Every expected value is calculated here from the formula or the sentence in the description of the function.
"""
import inspect, math, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
CASES = []


def case(name, says):
    def keep(f): CASES.append((name, says, f)); return f
    return keep


def attempt(f, *a, **k):
    try: return f(*a, **k)
    except Exception as e: return f"{type(e).__name__}: {str(e)[:90]}"


# ---- MetPy
@case("metpy.calc.water_latent_heat_melting", "Lm = Lm0 + (cpl - cpi)(T - T0), which is also sublimation minus vaporization")
def _():
    import metpy.calc as mc
    from metpy.units import units
    t = 258.15 * units.K
    return round(float((mc.water_latent_heat_sublimation(t) - mc.water_latent_heat_vaporization(t)).m)), round(float(mc.water_latent_heat_melting(t).m)), "J/kg at -15 degC"


@case("metpy.calc.angle_to_direction", "full names: 225 degrees is South West, as for an array")
def _():
    import metpy.calc as mc
    from metpy.units import units
    return str(mc.angle_to_direction(np.array([225, 225]) * units.deg, full=True)[0]), str(mc.angle_to_direction(225 * units.deg, full=True)), "one angle, full=True"


# ---- NeuroKit2
OBS, FIT = np.array([1., 2., 3., 4.]), np.array([1., 2., 3., 5.])


@case("neurokit2.fit_error", "R2, the share of explained variance: 1 - SSE / SST")
def _():
    import neurokit2 as nk
    return 1 - ((OBS - FIT) ** 2).sum() / ((OBS - OBS.mean()) ** 2).sum(), nk.fit_error(OBS, FIT)["R2"], f"y = 1 2 3 4, fit = 1 2 3 5 (a perfect fit gives {nk.fit_error(OBS, OBS)['R2']})"


@case("neurokit2.entropy_renyi", "logarithm to base 2: two equally likely outcomes carry 1 bit")
def _():
    import neurokit2 as nk
    return 1.0, nk.entropy_renyi(freq=np.array([.5, .5]), alpha=2)[0], "p = 0.5 0.5, alpha = 2"


@case("neurokit2.signal_timefrequency", "mode='complex' returns the complex result")
def _():
    import neurokit2 as nk
    signal = np.sin(2 * np.pi * 5 * np.arange(0, 2, .01))
    return "complex numbers", str(nk.signal_timefrequency(signal, sampling_rate=100, max_frequency=20, method="stft", window=1, mode="complex", show=False)[2].dtype), "type of the result"


@case("neurokit2.emg_analyze", "accepts a DataFrame of epochs with a Label column")
def _():
    import neurokit2 as nk
    signals, _ = nk.emg_process(nk.emg_simulate(duration=20, sampling_rate=1000, burst_number=3, random_state=1), sampling_rate=1000)
    epochs = nk.epochs_create(signals, events=[3000, 6000, 9000], sampling_rate=1000, epochs_start=-0.1, epochs_end=1.9)
    got = attempt(nk.emg_analyze, nk.epochs_to_df(epochs), sampling_rate=1000)
    return "a table", got if isinstance(got, str) else type(got).__name__, f"pandas {pd.__version__}"


@case("neurokit2.entropy_kolmogorov", "a number for any signal")
def _():
    import neurokit2 as nk
    got = attempt(nk.entropy_kolmogorov, np.array([0., 1., 1., 0., 1.] * 20))
    return "a finite number", got if isinstance(got, str) else got[0], "a signal with two values"


@case("neurokit2.ppg.ppg_methods", "method_quality='default' becomes 'templatematch'")
def _():
    import neurokit2 as nk
    return "templatematch", nk.ppg.ppg_methods()["method_quality"], "default call"


@case("neurokit2.rsp_analyze", "accepts a DataFrame of epochs with a Label column")
def _():
    import neurokit2 as nk
    signals, _ = nk.rsp_process(nk.rsp_simulate(duration=60, sampling_rate=100, random_state=1), sampling_rate=100)
    epochs = nk.epochs_create(signals, events=[1000, 2500, 4000], sampling_rate=100, epochs_start=-0.1, epochs_end=9)
    got = attempt(nk.rsp_analyze, nk.epochs_to_df(epochs), sampling_rate=100)
    return "a table", got if isinstance(got, str) else type(got).__name__, f"pandas {pd.__version__}"


@case("neurokit2.eog_features", "amplitude over velocity, in centiseconds, so the unit of the signal must not matter")
def _():
    import neurokit2 as nk
    t = np.arange(0, 12, .01); signal = sum(np.exp(-((t - c) / .12) ** 2) for c in (2, 5, 8)) - .05 + .01 * np.sin(2 * np.pi * .7 * t)
    peaks = np.array([200, 500, 800])
    ratio = lambda k: float(np.mean(nk.eog_features(k * signal, peaks, sampling_rate=100)["Blink_pAVR"]))
    return 1.0, ratio(10) / ratio(1), "ratio of the results for the same signal in mV and in tenths of mV"


@case("neurokit2.signal.signal_timefrequency.continuous_wt", "can be called with a signal alone")
def _():
    import importlib
    f = importlib.import_module("neurokit2.signal.signal_timefrequency").continuous_wt
    got = attempt(f, np.sin(2 * np.pi * 5 * np.arange(0, 2, .001)))
    return "frequencies, times and strengths", got if isinstance(got, str) else type(got).__name__, "default call"


# ---- pyet
@case("pyet.kimberly_penman", "w = u2 (0.4 + 0.14 exp(-((J-173)/58)^2)) + (0.605 + 0.345 exp(-((J-243)/80)^2))")
def _():
    import pyet
    from pyet.combination import _lambda_gamma_dlt_ea_es as parts
    day = pd.to_datetime(["2023-12-15"]); s = lambda v: pd.Series([v], index=day)
    t, u, rn, rh = s(3.), s(2.), s(.8), s(88.); j = 349
    _, g, d, l, ea, es = parts(100, None, t, None, None, None, None, rh, None)
    w = u * (0.4 + 0.14 * math.exp(-((j - 173) / 58) ** 2)) + (0.605 + 0.345 * math.exp(-((j - 243) / 80) ** 2))
    return float(((d * rn + g * (es - ea) * w) / (l * (d + g))).iloc[0]), float(pyet.kimberly_penman(t, u, rn=rn, rh=rh, elevation=100).iloc[0]), "mm/day, 15 December, 3 degC, wind 2 m/s"


@case("pyet.meteo_utils.calc_laieff", "option 2: 0.5 LAI, at most 2 for LAI above 4")
def _():
    from pyet import meteo_utils as m
    return [0.5, 1.5, 2.0], m.calc_laieff(pd.Series([1., 3., 5.]), 2).round(3).tolist(), "LAI = 1 3 5"


@case("pyet.meteo_utils.calc_res_surf", "option 1: effective leaf area is 0.5 LAI, so r_s = r_l / (0.5 LAI)")
def _():
    from pyet import meteo_utils as m
    return 100 / (0.5 * 3), float(m.calc_res_surf(lai=pd.Series([3.]), r_l=100, lai_eff=1, srs=0, co2=300).iloc[0]), "s/m, LAI = 3, r_l = 100"


# ---- SPOTPY
SEEN, GOOD, BAD, ERR = [5., 7., 6., 8., 9., 7.5], [5.1, 6.9, 6.1, 8.1, 8.9, 7.4], [1., 12., 2., 14., 3., 15.], [1.] * 6


@case("spotpy.objectivefunctions.pbias", "100 * sum(e - s) / sum(e)")
def _():
    from spotpy import objectivefunctions as o
    return 10.0, float(o.pbias([10, 20, 30], [9, 18, 27])), "observed 10 20 30, simulated 9 18 27"


@case("spotpy.likelihoods.SkewedStudentLikelihoodHeteroscedastic", "a likelihood value")
def _():
    from spotpy import likelihoods as l
    names = ["likelihood_nu", "likelihood_kappa", "likelihood_phi"]
    got = {str(attempt(l.SkewedStudentLikelihoodHeteroscedastic, SEEN, GOOD, ERR, ([nu, k, phi], names))) for nu in (3., 5., 20.) for k in (.5, 1., 2.) for phi in (0., .3)}
    return "a finite number", " or ".join(sorted(got)), "18 valid settings"


@case("spotpy.likelihoods.SkewedStudentLikelihoodHeteroscedasticAdvancedARModel", "a likelihood value")
def _():
    from spotpy import likelihoods as l
    names = ["likelihood_nu", "likelihood_kappa", "likelihood_phi"]
    got = {str(attempt(l.SkewedStudentLikelihoodHeteroscedasticAdvancedARModel, SEEN, GOOD, ERR, ([nu, k, phi], names))) for nu in (3., 5., 20.) for k in (.5, 1., 2.) for phi in (0., .3)}
    return "a finite number", " or ".join(sorted(got)), "18 valid settings"


@case("spotpy.likelihoods.gaussianLikelihoodHomoHeteroDataError", "the product of the densities, to be maximised")
def _():
    from spotpy import likelihoods as l
    dens = np.prod([math.exp(-0.5 * (a - b) ** 2) / math.sqrt(2 * math.pi) for a, b in zip(SEEN, GOOD)])
    good, bad = l.gaussianLikelihoodHomoHeteroDataError(SEEN, GOOD, ERR), l.gaussianLikelihoodHomoHeteroDataError(SEEN, BAD, ERR)
    return float(dens), float(good), f"a good model; a bad model gets {bad:.3f}, which is {'better' if bad > good else 'worse'}"


@case("spotpy.likelihoods.LikelihoodAR1WithC", "a log-likelihood, to be maximised")
def _():
    from spotpy import likelihoods as l
    good, bad = l.LikelihoodAR1WithC(SEEN, GOOD, ERR), l.LikelihoodAR1WithC(SEEN, BAD, ERR)
    return "good model above bad model", f"good {good:.4g}, bad {bad:.4g}", "the sign is reversed"


@case("spotpy.likelihoods.InverseErrorVarianceShapingFactor", "p = -G log(Var(E))")
def _():
    from spotpy import likelihoods as l
    return -10 * math.log(np.var([1, 2, 3, 4, 5])), float(l.InverseErrorVarianceShapingFactor([1, 2, 3, 4, 5], [0] * 5, G=10)), "errors 1 to 5, G = 10"


@case("spotpy.likelihoods.NashSutcliffeEfficiencyShapingFactor", "NaN when the errors vary more than the observations")
def _():
    from spotpy import likelihoods as l
    return "nan", str(attempt(l.NashSutcliffeEfficiencyShapingFactor, SEEN, BAD)), f"numpy {np.__version__}"


# ---- climate_indices
@case("climate_indices.compute.sum_to_scale", "accepts an array of time by cells")
def _():
    from climate_indices import compute
    got = attempt(compute.sum_to_scale, np.array([[1., 10.], [2., 20.], [3., 30.], [4., 40.], [5., 50.]]), 3)
    return "sums along time", got if isinstance(got, str) else str(got[-1]), "5 times, 2 cells, scale 3"


if __name__ == "__main__":
    from importlib.metadata import version
    print(", ".join(f"{p} {version(p)}" for p in ("metpy", "neurokit2", "pyet", "spotpy", "climate-indices", "numpy", "pandas")), "\n")
    show = lambda x: f"{x:.4g}" if isinstance(x, float) else str(x)
    for name, says, f in CASES:
        want, got, where = f()
        print(f"{name}\n  the description: {says}\n  expected {show(want)}   returned {show(got)}   ({where})\n")
    print(len(CASES), "functions")
