"""How far off was the heat stress index? The last release of pythermalcomfort with ln(1 + T) against the first one with ln(T).

Downloads the source archives of 4.4.2 and 4.4.3 from PyPI and runs `utci` of both. Needs the dependencies of pythermalcomfort."""
import io, json, os, subprocess, sys, tarfile, tempfile, urllib.request

POINTS = [(25, 50), (30, 60), (35, 60), (40, 40), (40, 80), (45, 50)]  # air temperature in degC, relative humidity in %
CODE = f"""
import json, warnings; warnings.filterwarnings("ignore")
from pythermalcomfort.models import utci
print(json.dumps([float(utci(tdb=t, tr=t, v=1.0, rh=h, round_output=False).utci) for t, h in {POINTS}]))
"""


def index(version, folder):
    files = json.load(urllib.request.urlopen(f"https://pypi.org/pypi/pythermalcomfort/{version}/json", timeout=30))["urls"]
    url = next(f["url"] for f in files if f["packagetype"] == "sdist")
    tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(url, timeout=60).read())).extractall(folder, filter="data")
    env = dict(os.environ, PYTHONPATH=os.path.join(folder, f"pythermalcomfort-{version}"), NUMBA_CACHE_DIR=os.path.join(folder, "numba"))
    return json.loads(subprocess.run([sys.executable, "-c", CODE], env=env, capture_output=True, text=True, check=True, cwd=folder).stdout.splitlines()[-1])


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        before, after = index("4.4.2", a), index("4.4.3", b)
    print("air temperature, humidity | 4.4.2 | 4.4.3 | difference in degC")
    for (t, h), x, y in zip(POINTS, before, after): print(f"{t} degC, {h}% | {x:.2f} | {y:.2f} | {x - y:+.2f}")
