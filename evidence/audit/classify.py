"""Counts for the proposal. The reading of each file was done by hand; the reasons are quoted so that anyone can disagree."""
import glob, json
NOT_FOR_AGENTS = {"mesa": "docs/apis/agent.md documents a class called Agent"}
# Files that say where the expected values in tests should come from, or ask for evidence from outside the code.
SOURCE_OF_VALUES = {
    "pvlib": ("AGENTS.md", "with a comment on where they came"),
    "statsmodels": ("AGENTS.md", "where* each reference value came"),
    "pylops": (".claude/skills/newop/SKILL.md", "independently computed expected result"),
    "clawpack": ("AGENTS.md", "Methods come from cited literature"),
}
MENTIONS_TESTS = "autogalaxy blosc2 catalystcoop.pudl clawpack cvxpy dask magpylib marimo montepy pandera pvlib pylops pymc quantecon scanpy solar-data-tools statsmodels xarray".split()
rows = [json.load(open(f)) for f in sorted(glob.glob("found/*.json"))]
read = [r for r in rows if r["status"] == "read"]
have = [r for r in read if r["files"] and r["name"] not in NOT_FOR_AGENTS]
for name, (path, words) in SOURCE_OF_VALUES.items():
    row = next(r for r in rows if r["name"] == name)
    assert words in row["files"][path], name
import re
for r in have:
    said = bool(re.search(r"\b(pytest|unit tests?|tests?/|regression tests?|writing tests|every (code )?change needs tests|focused, proportionate tests|test suite|tests)\b", "\n".join(r["files"].values()), re.I))
    if said != (r["name"] in MENTIONS_TESTS): print("look again:", r["name"], said)
json.dump({"listed": len(rows), "read": len(read), "with_instructions": len(have), "mention_tests": len(MENTIONS_TESTS), "say_where_values_come_from": len(SOURCE_OF_VALUES), "names": [r["name"] for r in have], "newest": max(r["released"] for r in read)}, open("counts.json", "w"), indent=1)
print(open("counts.json").read())
