# howwrong

[![tests](https://github.com/MichalZajkowski/howwrong/actions/workflows/test.yml/badge.svg)](https://github.com/MichalZajkowski/howwrong/actions/workflows/test.yml)

**How wrong could your results be before a test notices?**

Tests of research software often run a function without checking its result. Tests written by an AI tool after reading the code can do worse: they repeat the code's formula, so a mistake in the formula appears in both and the test passes. Coverage does not show either problem.

`howwrong` makes the result of one function wrong by a known amount, runs your own tests, and reports the smallest error they notice. Then it plants small mistakes in the formulas: a swapped digit, a lost unit conversion, a wrong sign. Everything happens in memory. Your files are never changed, no AI model is involved, and a time limit is kept.

> Status: early prototype, first written in December 2026 with the help of an AI tool (Claude).

## Try it in one minute

```bash
git clone https://github.com/MichalZajkowski/howwrong && cd howwrong
python -m pip install .
cd examples/heat
python -m pytest -q tests          # all green
python -m howwrong check heat      # what the green tests would miss
python -m howwrong compare heat --tests tests_from_docs   # where the code breaks its promise
```

The example has a real kind of mistake: two swapped digits in a published constant (234.12 instead of 243.12). Its tests are green, because one of them copied the constant.

```
1 of 2 checked functions could return a result that is 10% wrong, and every test would still pass.

| Function          | A result this wrong still passes | Tests that run it |
| `vapour_pressure` | 100% (twice the right value)     | 2                 |

Tests that compute the expected value with the code's own formula:
`test_saturation_vapour_pressure`
```

Tests written from the description disagree with the code, and `compare` says so:

```
| Function                       | Tests from the description | Disagree with the code | What to do                        |
| `saturation_vapour_pressure`   | 4                          | 3 (75%)                | Check the code against the source |
```

## Use it on your project

Install it next to your package, in the environment where your tests already run.

```bash
howwrong check mypackage --tests tests --budget 10m             # the whole package
howwrong check mypackage --changed-since main                   # only what you changed
howwrong check mypackage --only my_function --mistakes 10       # one function, or a module such as mypackage.solver
howwrong check mypackage --changed-since main --fail-over 10%   # exit code 1 if a 10% error goes unnoticed
```

Add `--report page.md` or `--json all.json` to keep the results.

### In GitHub Actions

```yaml
on: pull_request
jobs:
  howwrong:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
        with: { fetch-depth: 0 }
      - uses: actions/setup-python@v6
        with: { python-version: "3.12" }
      - run: python -m pip install . pytest
      - uses: MichalZajkowski/howwrong@main
        with:
          package: mypackage
          changed-since: origin/${{ github.base_ref }}
          budget: 5m
```

The page appears in the summary of the job. Nothing leaves your runner. [This is such a page](evidence/released/pyet.md), made for the published package pyet 1.5.0.

PySDM compiles its formulas, so it has a version of its own: [`pysdm`](pysdm).

### With an AI agent

[`skill/SKILL.md`](skill/SKILL.md) tells an agent to take expected values from outside the code, to fill gaps from the published source and not from the code, and never to change an expected value to match the code. [`skill/SPEC_TEMPLATE.md`](skill/SPEC_TEMPLATE.md) is the one page a researcher fills in first. `howwrong brief package.module.function` prints what a function promises without its code, for a person or an agent who writes the tests independently.

## How to read the page

| Part | Meaning |
|---|---|
| Smallest error noticed | The result was multiplied by 1.001, 1.01, 1.1 or 2 while the tests ran. Real numbers in floats, arrays, tables, containers and results with named fields are changed; counts, flags and text are not. |
| Planted mistakes | One change in one formula at a time. "Changed a result and no test noticed" is the line to act on. |
| Tests with the code's own formula | Found by comparing expressions. Names, order of terms and helper variables do not matter, and a named number such as `SLOPE = 0.31` counts as that number. A method that returns nothing is compared with the tests that use its class, if at least four operations agree. A formula that is rearranged or spread over several functions is not found. |
| 25% rule in `compare` | A single failing test is usually a mistake in the test. When a quarter or more of the tests written from the description fail, a person should look at the code. |

**Before you report a finding to a project that is not yours**, confirm it by hand: is the function meant for users, does the wrong value matter, and what does the published source say? `howwrong` is made for your own pull requests. A list of findings that nobody asked for costs other people's time.

## Limits

- It shows what the tests would miss. It does not show that the code is right.
- A result is only made larger, not smaller, so a test that checks only an upper limit looks better than it is.
- It changes one function at a time. A mistake in two functions that are tested against each other, such as an operator and its adjoint, needs a plugin like the one in [`evidence/pylops`](evidence/pylops).
- Functions compiled with numba or JAX are listed, not checked. A package that can switch the compiler off needs a small adapter, like the one in [`pysdm`](pysdm). Code outside Python is not looked at.
- Tests that need the network, or that give another answer each time, are left out and listed.
- A helper that only feeds a solver can be listed although a larger value there changes nothing. Helpers come last on the page.

## What we know so far

| Question | Answer | Data |
|---|---|---|
| Does the instruction change what an AI agent hands over? | In 36 functions with one planted mistake each, a failing test showed the mistake in 90% of the runs instead of 8%. The instruction and the order of the work did this: tests written before the model had seen the code or the check already showed the mistake in 91%. Our script held the code back until then. On right code a test failed for no good reason in 15% instead of 1%. Six mistakes that had really been published stayed hidden in 11 of 12 runs, because the descriptions do not say what is right. With the one-page template filled in, a test showed them in 6 of 12. | [`evidence/pilot2`](evidence/pilot2) |
| Does an agent keep this order when it can open every file? | Mostly. In an ordinary repository, with the instruction as `AGENTS.md`, two low-cost models wrote their tests before they saw the code in 133 of 144 runs, and without it in none. A failing test showed the planted mistake in 94% of the runs instead of 33%. On right code a test failed for no good reason in 11% instead of 0%. These were small tasks, one function each. | [`evidence/pilot3`](evidence/pilot3) |
| Does this happen in careful projects? | Yes. In November 2026 statsmodels merged a test, written with an AI agent, that repeats a wrong formula of the code. The pull request reported independent references and a successful mutation check. The project corrected both five weeks later. The check names that test, after we extended it for this case. | [`evidence/statsmodels`](evidence/statsmodels) |
| Can it lead to a mistake in established code? | Yes. PySDM, a cloud model, has 1,671 passing unit tests. An adapted version of the check pointed to its heating formula, which has one factor too many in all 195 releases since July 2021. Near the ground the air gets 10% too much heat, and 7 km up 46% too little. The maintainers were told on 30 December 2026 and opened [a correction](https://github.com/open-atmos/PySDM/pull/2034) two hours later. | [`evidence/pysdm`](evidence/pysdm) |
| How often do projects correct such mistakes, and would the check have pointed there? | In eight weeks PyLops, pvlib and pythermalcomfort merged 55 pull requests that changed both code and tests. Thirteen of them, all in PyLops and pvlib, corrected a result that had been wrong for two to nine years while the tests passed. On the code before them the check points at three. In five more the tests were strict, but no test had the case or the test had stored the wrong value. Five it cannot measure yet. | [`evidence/corrected`](evidence/corrected) |
| What would the tests of released packages miss? | On six packages, 48 of 1,327 functions could return a result that is 10% wrong with every test green. For some helpers that is harmless. In pyet it was not: two of its functions do differ from the published equations, and in a made-up year of Dutch weather they come out about a quarter and a third too low. | [`evidence/released`](evidence/released) |
| Is it any use for a pull request that waits for review? | We tried it on two that an AI agent had written for pythermalcomfort. The tests of both notice an error of 0.1%. In one, two new tests calculate the expected value with the code's own line, so a person knows which two numbers to compare with the standard. | [`evidence/agent-prs`](evidence/agent-prs) |
| Does published code do what its description says? | In 22 of 135 functions the newest release does something else. | [`evidence/wild`](evidence/wild) |
| Do projects tell agents where expected values should come from? | 4 of 168 packages do. The test template of one of them accepts an operator that returns twice the right value. | [`evidence/audit`](evidence/audit) |
| Can careful tests have a blind spot? | PyLops tests its operators with a dot test and an inversion. We doubled one operator at a time, forward and adjoint, and for 12 of 63 every test stayed green. Two of these tests have an input that is zero everywhere. | [`evidence/pylops`](evidence/pylops) |
| What does it say about its own tests? | The first run found two readers of its command line whose numbers no test looked at. They have tests now, and an error of 0.1% in any of its nine numerical functions is noticed. | [`tests/test_cli.py`](tests/test_cli.py) |

## Try it with your group

We plan to try the instruction, the check and the template with three research groups, on their own pull requests, between mid-May and the end of July 2027, if the project is funded. [`PILOT.md`](PILOT.md) is the draft protocol: what a group does, what is recorded, what counts as success. If that could be you, open an issue.

## Related work

The idea of making a scientific result slightly wrong and asking which tests notice goes back to the mutation sensitivity testing of Daniel Hook and Diane Kelly ([2009](https://doi.org/10.1109/MCSE.2009.200)).

General mutation testing tools for Python, such as [mutmut](https://pypi.org/project/mutmut/) and [cosmic-ray](https://pypi.org/project/cosmic-ray/), change code and report which changes survive. `howwrong` answers a narrower question that matters for numerical results: how large an error can pass, within a time limit, on one page. The two answers can differ. On the example above, mutmut 3.10.0 reports that the tests notice 15 of 18 changes, which sounds good. The same tests let `vapour_pressure` return twice the right value.

[Second Witness](https://github.com/KarimHassan/second-witness) lets an AI model write tests from the description alone and lists where the code disagrees. If you look for mistakes in code you already have, try it, and read its author's own trial first: an AI review of the code found far more real mistakes. `howwrong` needs no model for its check, and it looks at the tests you keep: what they would miss, today and after later changes.

## Licence

Apache-2.0
