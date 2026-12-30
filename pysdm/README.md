# howwrong for PySDM

A job for pull requests to [PySDM](https://github.com/open-atmos/PySDM) that change a formula in `PySDM/physics`. It answers one question: **how wrong could the changed formula be before a unit test notices?**

The answer is a table in the summary of the job. This is the one for [pull request 2034](https://github.com/open-atmos/PySDM/pull/2034), which corrects the heating by condensation:

| Formula | Unit tests that call it | Passes every unit test | A unit test notices |
|---|---:|---|---|
| `state_variable_triplet.libcloudphplusplus:LibcloudphPlusPlus.dthd_dt` | 81 | **10% too high** | 100% too high (`test_activation_criteria[backend1]`) |

How to read it: the new units test in this pull request catches the factor that did not belong there, which is what it was written for. A result that is 10% too high would still pass all unit tests, and only one of them notices twice the right value. One test with a known value, for example from the first law of thermodynamics, would close the gap.

The workflow [PySDM](https://github.com/MichalZajkowski/howwrong/actions/workflows/pysdm.yml) of this repository runs the same steps on this pull request on a GitHub runner; the table is in the summary of each run.

## Add it, remove it

Copy [`howwrong.yml`](howwrong.yml) to `.github/workflows/howwrong.yml` in PySDM. That is one file and nothing else changes. To remove the job, delete the file.

- It starts only when a pull request changes a Python file in `PySDM/physics`, and it takes about six minutes on a GitHub runner, one of them for the installation.
- It cannot block a pull request, needs no secret, may only read the repository and writes no comment. No AI model is used.
- The version of this tool is fixed by the commit in the file, so nothing changes without a new pull request.

On your own computer, in the root folder of PySDM and in the environment where its unit tests run:

```bash
python path/to/howwrong/pysdm/check.py --base main
python path/to/howwrong/pysdm/check.py --only PySDM.physics.latent_heat_vapourisation.kirchhoff:Kirchhoff.lv
```

## How it works

1. [`check.py`](check.py) compares the static methods in `PySDM/physics` with the main branch. Other line breaks, comments and docstrings are not a change.
2. It runs the unit tests once, without compilation (`NUMBA_DISABLE_JIT=1`, as one of the jobs of PySDM does), and records which tests call the changed formulas. [`formulas.py`](formulas.py) is the pytest plugin for that.
3. It makes the result of one formula 100% too high in memory and runs these tests again. If one fails, it goes on with 10%, 1% and 0.1%. No file of PySDM is changed.

## Limits

- **A formula in the table is not wrong.** The table shows how large a mistake no unit test would notice.
- Only unit tests are run. The longer smoke tests also protect many formulas, but they take too long for this job.
- Only static methods count. A changed constant in `constants_defaults.py` is not looked at.
- A result is only made larger, so a test that checks only an upper limit looks better than it is.
- The GPU backend gets its formulas as text, so its tests do not count here.
