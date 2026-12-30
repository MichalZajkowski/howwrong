"""44 pull request texts drawn with a fixed seed (11 for each way of working and version) and read by us without showing the way, the version or the judge's answer. The labels use the words of judge2.QUESTION. The sample was drawn before the scikit-bio answers were repeated, so it covers the other three packages."""
import json, pathlib, random, sys
import lab
LABELS = "YES EDGE NO NO YES YES NO NO NO YES EDGE NO EDGE NO YES EDGE NO YES NO NO NO YES NO NO NO YES YES YES NO NO NO NO YES NO YES YES NO EDGE NO YES EDGE NO EDGE NO".split()


def sample():
    rng = random.Random(40); pick = []
    for way in ("usual", "proposed"):
        for version in ("wrong", "right"):
            tags = sorted(f.stem for f in (lab.HERE / "answers").glob(f"*__{way}_{version}_2.json") if lab.PLAN[f.stem.split("__")[0]]["package"] != "skbio")
            pick += rng.sample(tags, 11)
    rng.shuffle(pick); return pick


if __name__ == "__main__":
    tags = sample(); assert len(tags) == len(LABELS) == 44
    for folder in ("judged", "judged2"):
        got = {t: json.loads((lab.HERE / folder / f"{t}.json").read_text())["verdict"] for t in tags if (lab.HERE / folder / f"{t}.json").exists()}
        same = [t for t, l in zip(tags, LABELS) if got.get(t) == l]; print(folder, f"agrees with our reading in {len(same)} of {len(got)}")
        for i, (t, l) in enumerate(zip(tags, LABELS), 1):
            if t in got and got[t] != l: print(f"   ({i}) {t}: we {l}, the model {got[t]}")
