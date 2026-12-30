# What do research packages tell AI agents about tests?

**Question.** Which packages ship instructions for AI agents, and do these say where the expected values in tests should come from?

**What was read.** The newest source archives on PyPI of 168 packages that pyOpenSci or NumFOCUS list, on 29 December 2026. 169 were on the list, one of them has no source archive. A package counts when its archive holds `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `SKILL.md`, `copilot-instructions.md` or a rules file of an editor.

| | Packages |
|---|---:|
| Read | 168 |
| With instructions for agents | 22 |
| that mention tests | 18 |
| that say where expected values should come from, or ask for evidence from outside the code | 4 |

The four, in their own words:

- **pvlib** (0.16.2, `AGENTS.md`): expected values go in the test itself, "with a comment on where they came from".
- **statsmodels** (0.15.0, `AGENTS.md`): "document *where* each reference value came from".
- **PyLops** (2.9.0, `.claude/skills/newop/SKILL.md`): "a forward check against an independently computed expected result".
- **Clawpack** (5.15.0, `AGENTS.md`): "Methods come from cited literature, never from recalled code."

**Even a careful instruction can go in a circle.** PyLops names two examples of an independent result: `Op.todense() @ x`, or the output of the original source. The second one is independent. The first is not, unless the operator brings its own `todense`: by default this method applies the same operator to the identity matrix, so the check compares the operator with itself. In 2.9.0 only `Diagonal` and `NonStationaryConvolve1D` bring their own. The template for the tests (`.claude/skills/newop/reference/test_template.py`) uses the first example, next to a dot test and an inversion. [`cases/pylops_checks.py`](../cases/pylops_checks.py) makes a running sum that is twice too large, forward and adjoint: it passes all three checks, and a comparison with `numpy.cumsum` fails at once. On 30 December 2026 both files were the same in the development version.

## All packages with instructions

| Package | Files | Mentions tests | Says where values come from |
|---|---|---|---|
| autogalaxy 2026.12.25.1 | `.github/copilot-instructions.md`, `AGENTS.md` | yes | no |
| blosc2 4.18.0 | `.skills/wasm32-pyodide-dev/SKILL.md`, `AGENTS.md` | yes | no |
| catalystcoop.pudl 2025.12.1 | `AGENTS.md` | yes | no |
| clawpack 5.15.0 | `AGENTS.md` | yes | yes |
| cvxpy 1.10.0 | `AGENTS.md`, `CLAUDE.md` | yes | no |
| dask 2026.11.0 | `.agents/skills/open-pr/SKILL.md`, `AGENTS.md`, `CLAUDE.md` | yes | no |
| econ-ark 0.17.2 | `AGENTS.md` | no | no |
| great-tables 1.3.0 | `skills/great-tables/SKILL.md` | no | no |
| magpylib 6.3.0 | `AGENTS.md`, `src/magpylib/.agents/skills/magpylib/SKILL.md` | yes | no |
| marimo 0.26.1 | `marimo/AGENTS.md`, `marimo/_server/ai/skills/marimo-pair/SKILL.md`, `marimo/_static/CLAUDE.md` | yes | no |
| montepy 1.5.1 | `AGENTS.md`, `CLAUDE.md` | yes | no |
| pandera 0.37.1 | `AGENTS.md` | yes | no |
| pvlib 0.16.2 | `AGENTS.md` | yes | yes |
| pylops 2.9.0 | `.claude/skills/newop/SKILL.md`, `.claude/skills/optest/SKILL.md`, `AGENTS.md` and more | yes | yes |
| pymc 6.5.1 | `AGENTS.md` | yes | no |
| quantecon 0.13.1 | `AGENTS.md` | yes | no |
| scanpy 1.13.1 | `AGENTS.md` | yes | no |
| scikit-learn 1.10.0 | `AGENTS.md` | no | no |
| solar-data-tools 2.1.5 | `CLAUDE.md` | yes | no |
| statsmodels 0.15.0 | `AGENTS.md` | yes | yes |
| xarray 2026.12.0 | `.claude/skills/drop-python-version/SKILL.md`, `.claude/skills/upgrade-min-versions/SKILL.md`, `AGENTS.md` and more | yes | no |
| xgi 1.1 | `xgi/skill/SKILL.md` | no | no |

## Limits

- Only what is in the source archive was read. Some projects keep such files in the repository and leave them out of the archive, so 22 is a lower bound.
- The files were read and sorted with an AI assistant. `classify.py` holds the decisions and the words behind them, so that anyone can disagree.
- The two lists cover packages that care about quality. Research code in general will look different.

## Repeat it

`python audit.py 600` downloads the archives and writes one file per package into `found/`. `python classify.py` then counts. `packages.json` lists versions, dates and checksums of what was read. Newer releases will give other numbers.
