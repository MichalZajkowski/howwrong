"""Which research packages ship instructions for AI agents in their newest source archive on PyPI, and what do these say about tests?"""
import concurrent.futures as cf, io, json, re, sys, tarfile, time, urllib.request, zipfile
from pathlib import Path
PYOPENSCI = """lintquarto tda-mapper c4dynamics autogalaxy plenoptic felupe pyinterpolate fluidimage astropy galassify galfitools swiftgalaxy pymultifit
blockingpy cheminformant cynetdiff greopy piva solar-data-tools neonutilities montepy petrofit pypartmc astrodata plot-phylo great-tables sourmash quadratik
thztools stingray pooltool-billiards harmonize-wq automata-lib astromartini sleplet zodipy xnemogcm eomaps sciform ncompare biocypher cardsort python-graphblas
bibat afscgap crowsetta pynteny jointly devicely phenopype openomics pystiche pyrolite movingpandas pandera earthpy nbless""".split()
NUMFOCUS = """numpy matplotlib pandas scipy papermill cmdstanpy pymc tables sympy fenics-ufl yt econ-ark astropy sunpy quantecon cantera bokeh xarray blosc2 dask zarr
mdanalysis scikit-image scikit-learn arviz networkx gdal sgkit nibabel napari cupy pybamm spyder gammapy geopandas scanpy panel petsc4py parsl
aesara aiida-core asteroid awkward bqplot catalyst clawpack colour-science cvxpy cython dash retriever devito equadratures optimagic freemocap gensim geomstats ipyvizzu
magpylib manim mesa neo netket numba obspy orange3 polars poliastro pomegranate optuna pvlib pyhf pyiron pylops pymor pysal python-graphblas pysat pytorch-ignite pyvista
qutip radis scikit-bio signac skypy solcore statsmodels ibis-framework westpa aeon yellowbrick xgi pydmd stumpy skforecast festim gpjax toqito folium snakemake sunpeek bambi
cooltools catalystcoop.pudl sparse bayesflow highspy sbi narwhals marimo albumentations pymatgen uxarray brainglobe""".split()
FILES = re.compile(r"(^|/)(AGENTS?\.md|CLAUDE\.md|GEMINI\.md|copilot-instructions\.md|\.cursorrules|\.windsurfrules|SKILLS?\.md|\.cursor/rules/[^/]+)$", re.I)
OUT = Path("found"); OUT.mkdir(exist_ok=True)


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "python-urllib"}), timeout=50).read()


def one(name):
    file = OUT / f"{name}.json"
    if file.exists():
        return json.loads(file.read_text())
    row = {"name": name}
    try:
        info = json.loads(get(f"https://pypi.org/pypi/{name}/json"))
        row.update(version=info["info"]["version"], summary=(info["info"]["summary"] or "")[:120])
        sdist = [u for u in info["urls"] if u["packagetype"] == "sdist"]
        if not sdist:
            row["status"] = "no source archive"
        elif sdist[0]["size"] > 120e6:
            row["status"] = f"archive too large ({sdist[0]['size'] // 10**6} MB)"
        else:
            row["released"] = sdist[0]["upload_time"][:10]
            data = io.BytesIO(get(sdist[0]["url"])); found = {}; ci = tests = False
            if sdist[0]["filename"].endswith(".zip"):
                box = zipfile.ZipFile(data)
                names = [(n, lambda n=n: box.read(n)) for n in box.namelist()]
            else:
                box = tarfile.open(fileobj=data)
                names = [(m.name, lambda m=m: box.extractfile(m).read()) for m in box if m.isfile()]
            for path, read in names:
                inner = path.split("/", 1)[-1]
                ci = ci or inner.startswith(".github/")
                tests = tests or bool(re.search(r"(^|/)tests?/", inner))
                if FILES.search(inner):
                    try: found[inner] = read().decode("utf-8", "replace")
                    except Exception: found[inner] = ""
            row.update(status="read", files=found, repository_files=ci, has_tests=tests)
    except Exception as e:
        row["status"] = f"error: {str(e)[:80]}"
        return row
    file.write_text(json.dumps(row))
    return row


if __name__ == "__main__":
    names = sorted(set(PYOPENSCI) | set(NUMFOCUS)); started = time.time(); limit = float(sys.argv[1]) if len(sys.argv) > 1 else 50
    with cf.ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(lambda n: one(n) if time.time() - started < limit or (OUT / f"{n}.json").exists() else {"name": n, "status": "not yet"}, names))
    import collections
    print(len(names), "packages", collections.Counter(r["status"].split(" (")[0].split(":")[0] for r in rows))
    print("with instructions:", [(r["name"], list(r["files"])[:4]) for r in rows if r.get("files")])
    print("problems:", [(r["name"], r["status"]) for r in rows if r["status"].startswith(("error", "archive"))])
