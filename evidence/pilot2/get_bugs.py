"""Downloads the source archives of the versions before and after each real mistake from PyPI."""
import json, sys, urllib.request, os, tarfile
def get(name, v):
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bugs", f"{name}-{v}")
    if os.path.exists(d): return d
    j = json.load(urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{v}/json", timeout=20)); s = [u for u in j["urls"] if u["packagetype"] == "sdist"][0]
    os.makedirs(d); f = f"{d}/{s['filename']}"; urllib.request.urlretrieve(s["url"], f)
    with tarfile.open(f) as t: t.extractall(d, filter="data")
    os.remove(f); return d + " " + s["upload_time"][:10]
for a in sys.argv[1:] or "pythermalcomfort==4.4.2 pythermalcomfort==4.4.3 pythermalcomfort==4.6.2 pythermalcomfort==4.7.0 pythermalcomfort==4.1.0 pythermalcomfort==4.2.0 pvlib==0.10.4 pvlib==0.10.5".split():
    n, v = a.split("=="); print(get(n, v))
