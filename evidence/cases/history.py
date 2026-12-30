"""In which releases of a package does this line of code occur? Reads every release on PyPI (the wheel, else the source archive).

Usage: python history.py <package> <regular expression> [folder for the downloads]"""
import concurrent.futures as cf
import io, json, re, sys, tarfile, time, urllib.request, zipfile
from pathlib import Path


def fetch(url, folder):
    file = folder / url.split("/")[-1]
    for wait in (1, 3, 6):
        if file.exists():
            return file.read_bytes()
        try:
            file.write_bytes(urllib.request.urlopen(url, timeout=60).read())
        except OSError:
            time.sleep(wait)
    raise RuntimeError(f"could not download {url}")


def sources(raw, name):
    if name.endswith((".whl", ".zip")):
        archive = zipfile.ZipFile(io.BytesIO(raw))
        return [archive.read(n) for n in archive.namelist() if n.endswith(".py") and "/tests/" not in n]
    archive = tarfile.open(fileobj=io.BytesIO(raw))
    return [archive.extractfile(m).read() for m in archive.getmembers() if m.isfile() and m.name.endswith(".py") and "/tests/" not in m.name]


def main(package, pattern, folder="releases"):
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    releases = json.load(urllib.request.urlopen(f"https://pypi.org/pypi/{package}/json", timeout=30))["releases"]

    def look(version):
        files = [f for f in releases[version] if f["filename"].endswith((".whl", ".zip", ".tar.gz"))]
        if not files:
            return None
        f = min(files, key=lambda x: (x["packagetype"] != "bdist_wheel", x["size"]))
        found = any(re.search(pattern, text.decode("utf-8", "replace")) for text in sources(fetch(f["url"], folder), f["filename"]))
        return min(x["upload_time"] for x in files), version, found

    with cf.ThreadPoolExecutor(8) as pool:
        rows = sorted(r for r in pool.map(look, releases) if r)
    hit = [r for r in rows if r[2]]
    print(f"{package}: {len(rows)} releases on PyPI, the line occurs in {len(hit)}")
    if hit:
        print(f"first {hit[0][1]} ({hit[0][0][:10]}), last {hit[-1][1]} ({hit[-1][0][:10]}), newest release {rows[-1][1]} ({rows[-1][0][:10]})")
        inside = rows[rows.index(hit[0]):rows.index(hit[-1])]
        print("releases in between without the line:", [r[1] for r in inside if not r[2]] or "none")


if __name__ == "__main__":
    main(*sys.argv[1:4])
