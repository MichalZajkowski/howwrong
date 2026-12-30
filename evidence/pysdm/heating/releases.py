"""In how many releases on PyPI does dthd_dt multiply by rhod? Downloads all of them, about 100 MB. Needs only Python."""
import io, json, re, tarfile, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor

get = lambda url: urllib.request.urlopen(url, timeout=60).read()
releases = {v: files for v, files in json.loads(get("https://pypi.org/pypi/PySDM/json"))["releases"].items() if files}


def has_factor(version):
    file = sorted(releases[version], key=lambda f: f["packagetype"] != "bdist_wheel")[0]
    data = io.BytesIO(get(file["url"]))
    if file["filename"].endswith(".whl"):
        z = zipfile.ZipFile(data)
        texts = [z.read(n).decode() for n in z.namelist() if "state_variable_triplet" in n and n.endswith(".py")]
    else:
        t = tarfile.open(fileobj=data)
        texts = [t.extractfile(m).read().decode() for m in t if "state_variable_triplet" in m.name and m.name.endswith(".py")]
    found = [m.group(1) for text in texts for m in re.finditer(r"def dthd_dt\([^)]*\):\s*return ([^\n]*)", text)]
    return bool(found) and all(line.replace(" ", "").endswith("thd*rhod") for line in found)


with ThreadPoolExecutor(8) as pool: answers = dict(zip(releases, pool.map(has_factor, releases)))
first = min(releases, key=lambda v: releases[v][0]["upload_time"])
print(f"{sum(answers.values())} of {len(answers)} releases, the first is {first} of {releases[first][0]['upload_time'][:10]}")
