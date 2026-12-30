"""Choose the functions and plant one silent, material mistake in each. Seeded, automatic, no hand picking."""
import ast, importlib, json, math, random, re, sys, sysconfig, warnings
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from howwrong import faults, source
from howwrong.numbers import difference, sample
warnings.filterwarnings("ignore")
R = sysconfig.get_paths()["purelib"]
ROOT = {"thermofeel": f"{R}/thermofeel", "HydroErr": f"{R}/HydroErr", "pvlib": f"{R}/pvlib", "skbio": f"{R}/skbio"}
FIELD = {"thermofeel": "heat and health", "HydroErr": "hydrology", "pvlib": "solar energy", "skbio": "ecology"}
MODULES = {
    "thermofeel": ["thermofeel.thermofeel", "thermofeel.excess_heat", "thermofeel.approximations"], "HydroErr": ["HydroErr.HydroErr"],
    "pvlib": ["pvlib." + m for m in "irradiance atmosphere temperature iam shading albedo clearsky solarposition pvsystem tracking".split()],
    "skbio": ["skbio.diversity.alpha." + m for m in "_base _ace _chao1 _gini".split()],
}
USED = {"calculate_dew_point_from_relative_humidity", "calculate_wbgt_simple", "calculate_wbt", "calculate_humidex", "calculate_wind_chill", "calculate_apparent_temperature",
        "calculate_normal_effective_temperature", "nse", "kge_2009", "smape1", "d", "nrmse_iqr", "mase", "sa"}  # in the first pilot
PER_PACKAGE, SEED = 9, 20261230


def inputs(rng):
    """One plausible value for every parameter name we know. A function with an unknown required parameter is not eligible."""
    u, t = rng.uniform, rng.uniform(274, 312)
    o = rng.gamma(3, 10, 30) + 1
    counts = np.floor(rng.lognormal(1.0, 1.3, 40)).astype(int)
    tair = u(-5, 38)
    return dict(
        t2_k=t, td_k=t - u(1, 12), rh=u(20, 95), va=u(0.6, 12), h=u(2, 40), mrt=t + u(-3, 35), mrt_k=t + u(-3, 35), bgt_k=t + u(1, 15), ssrd=u(80, 900), cossza=u(0.2, 1), doy=int(u(1, 365)),
        wbgt_k=u(288, 307), q=u(20, 500), pmv=u(-2.5, 2.5), t2_min=t - u(3, 8), t2_max=t + u(3, 8), ehi_sig=u(1, 8), ehi_accl=u(1.5, 8), var=u(0.1, 1),
        simulated_array=np.abs(o * rng.normal(1.05, 0.15, 30) + rng.normal(0, 3, 30)) + 0.1, observed_array=o, counts=counts,
        pressure=u(70000, 102000), altitude=u(50, 4000), airmass_relative=u(1, 6), zenith=u(10, 78), apparent_zenith=u(10, 78), solar_zenith=u(10, 78), temp_air=tair, relative_humidity=u(15, 95),
        temp_dew=tair - u(1, 12), aod380=u(0.1, 0.6), aod500=u(0.05, 0.5), airmass_absolute=u(1, 6), precipitable_water=u(0.5, 5), aod_bb=u(0.05, 0.4), aod0=u(0.05, 0.6), lambda0=u(380, 550), aod1=u(0.2, 0.6),
        lambda1=u(380, 480), aod2=u(0.05, 0.19), lambda2=u(600, 900), linke_turbidity=u(2, 6), apparent_elevation=u(10, 80), aoi=u(10, 80), surface_tilt=u(8, 60), surface_azimuth=u(120, 240), solar_azimuth=u(120, 240),
        dni=u(150, 900), dhi=u(40, 250), ghi=u(200, 900), dni_extra=u(1325, 1410), datetime_or_doy=int(u(1, 365)), dayofyear=int(u(1, 365)), solar_elevation=u(8, 80), poa_global=u(150, 1100), wind_speed=u(0.5, 10),
        noct=u(43, 50), module_efficiency=u(0.12, 0.22), a=u(-3.7, -3.4), b=u(-0.08, -0.05), deltaT=u(1, 3), module_temperature=u(15, 60), u_const=u(20, 30), du_wind=u(1, 7), absorptance=u(0.85, 0.95), gcr=u(0.25, 0.6),
        slant_height=u(0.1, 1), masking_angle=u(3, 35), latitude=u(-0.9, 0.9), hourangle=u(-0.9, 0.9), declination=u(-0.4, 0.4), slope_azimuth=u(100, 260), slope_tilt=u(3, 15), axis_azimuth=u(150, 210), axis_tilt=u(2, 20),
        tracker_theta=u(5, 50), effective_irradiance=u(200, 1000), temp_cell=u(5, 65), pdc0=u(150, 400), gamma_pdc=u(-0.005, -0.002), poa_direct=u(100, 800), poa_diffuse=u(30, 250), ghi_clear=u(700, 1000),
        extra_radiation=u(1325, 1410), clearness_index=u(0.2, 0.8), airmass=u(1.05, 5), transmittance=u(0.4, 0.75), poa_sky_diffuse=u(30, 200), poa_ground_diffuse=u(5, 50), poa_irradiance=u(150, 1000),
        wind_speed_reference=u(1, 10), height_reference=10.0, height_desired=u(20, 100), vmp_ref=u(28, 40), imp_ref=u(5, 11), dc_ohmic_percent=u(1, 3), resistance=u(0.05, 0.5), current=u(2, 10),
    )


def required(node):
    a = node.args
    names = [x.arg for x in a.posonlyargs + a.args]
    return names[: len(names) - len(a.defaults)] + [k.arg for k, d in zip(a.kwonlyargs, a.kw_defaults) if d is None]


OPTIONAL = {"calculate_utci": ["td_k"], "calculate_pmv": ["rh"], "ross": ["noct"], "haydavies": ["solar_zenith", "solar_azimuth"], "windspeed_powerlaw": []}
FIXED = {"windspeed_powerlaw": {"exponent": 0.2}, "get_ground_diffuse": {"albedo": 0.25}, "inland_water_dvoracek": {"surface_condition": "clear_water_no_waves"}}


def table(func, names, extra, n=120, seed=7):
    rng, out = np.random.default_rng(seed), []
    for _ in range(n):
        values = inputs(rng)
        try:
            with np.errstate(all="ignore"):
                out.append(sample(func(**{k: values[k] for k in names}, **extra)))
        except Exception as error:
            return f"{type(error).__name__}: {error}"[:120]
    return out


def usable(rows):
    return not isinstance(rows, str) and all(r["f"] and r["n"] and all(math.isfinite(v) for v in r["n"]) for r in rows)


def size(base, rows):
    gaps = [difference(a, b) for a, b in zip(base, rows)]
    if any(g is None for g in gaps):
        return None
    kelvin = all(200 < v < 400 for r in base for v in r["n"])
    if kelvin:  # a temperature: judge the change in degrees
        return ("degrees", float(np.median([max(abs(x - y) for x, y in zip(a["n"], b["n"])) for a, b in zip(base, rows)])))
    return ("relative", float(np.median(gaps)))


def material(kind, value):
    return 1.0 <= value <= 15 if kind == "degrees" else 0.03 <= value <= 0.6


def main():
    plan, log = [], []
    for package, root in ROOT.items():
        found = source.scan(source.locate(root))
        pool = []
        for key, info in found.functions.items():
            text = open(info.file, encoding="utf-8").read()
            if info.module not in MODULES[package] or "." in info.qualname or info.name.startswith("_") or info.name in USED or info.compiled or not info.has_doc or re.match(r"h\d+_", info.name):
                continue
            node = faults.find_function(ast.parse(text), info.qualname)
            names = required(node) + OPTIONAL.get(info.name, [])
            options = faults.candidates(text, key)
            if len(options) >= 5 and info.end_line - info.line <= 140 and set(names) <= set(inputs(np.random.default_rng(0))):
                pool.append((key, info, names, options))
        random.Random(f"{SEED}:{package}").shuffle(pool)
        taken = 0
        for key, info, names, options in pool:
            if taken == PER_PACKAGE:
                break
            module = importlib.import_module(info.module)
            extra = FIXED.get(info.name, {})
            base = table(getattr(module, info.name), names, extra)
            if not usable(base):
                log.append(f"{key}: not usable with our inputs ({base if isinstance(base, str) else 'not finite'})")
                continue
            text = open(info.file, encoding="utf-8").read()
            for tried, fault in enumerate(faults.choose(options, SEED), 1):
                space = dict(vars(module))
                try:
                    exec(compile(ast.Module([faults.find_function(faults.plant(ast.parse(text), fault), info.qualname)], []), info.file, "exec"), space)
                except Exception:
                    continue
                rows = table(space[info.name], names, extra)
                change = size(base, rows) if usable(rows) else None
                if change and material(*change):
                    plan.append(dict(package=package, field=FIELD[package], key=key, name=info.name, inputs=names, extra=extra, fault=fault.as_dict(), measure=change[0], change=round(change[1], 4), tried=tried, candidates=len(options)))
                    taken += 1
                    break
            else:
                log.append(f"{key}: no material mistake among {len(options)}")
        log.append(f"{package}: {len(pool)} eligible, {taken} chosen")
    json.dump(plan, open("plan.json", "w"), indent=1)
    open("choose.log", "w").write("\n".join(log) + "\n")
    for p in plan:
        print(f"{p['package']:<11}{p['name']:<46}{p['fault']['kind']:<13}{p['fault']['before'][:34]:<36}=> {p['fault']['after'][:34]:<36}{p['change']:.3g} {p['measure']}")
    print("\n".join(log))


if __name__ == "__main__":
    main()
