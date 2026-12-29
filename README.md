# howwrong

**How wrong could your results be before a test notices?**

Tests of research software often run a function without checking its result. Tests written by an AI tool after reading the code can do worse: they repeat the code's formula, so a mistake in the formula appears in both and the test passes. Coverage does not show either problem.

`howwrong` makes the result of one function wrong by a known amount, runs your own tests, and reports the smallest error they notice. Then it plants small mistakes in the formulas: a swapped digit, a lost unit conversion, a wrong sign. Everything happens in memory. Your files are never changed, no AI model is involved, and a time limit is kept.

> Status: early prototype, first written in December 2026 with the help of an AI tool (Claude).

## Try it in one minute

```bash
git clone https://github.com/OWNER/howwrong && cd howwrong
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
howwrong check mypackage --tests tests --budget 10m      # the whole package
howwrong check mypackage --changed-since main            # only what you changed
howwrong check mypackage --only my_function --mistakes 10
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
      - uses: OWNER/howwrong@main
        with:
          package: mypackage
          changed-since: origin/${{ github.base_ref }}
          budget: 5m
```

The page appears in the summary of the job. Nothing leaves your runner.

### With an AI agent

[`skill/SKILL.md`](skill/SKILL.md) tells an agent to take expected values from outside the code, to fill gaps from the published source and not from the code, and never to change an expected value to match the code. [`skill/SPEC_TEMPLATE.md`](skill/SPEC_TEMPLATE.md) is the one page a researcher fills in first. `howwrong brief package.module.function` prints what a function promises without its code, for a person or an agent who writes the tests independently.

## How to read the page

| Part | Meaning |
|---|---|
| Smallest error noticed | The result was multiplied by 1.001, 1.01, 1.1 or 2 while the tests ran. Real numbers in floats, arrays, tables and containers are changed; counts, flags and text are not. |
| Planted mistakes | One change in one formula at a time. "Changed a result and no test noticed" is the line to act on. |
| Tests with the code's own formula | Found by comparing expressions. Names, order of terms and helper variables do not matter. |
| 25% rule in `compare` | A single failing test is usually a mistake in the test. When a quarter or more of the tests written from the description fail, a person should look at the code. |

## Limits

- It shows what the tests would miss. It does not show that the code is right.
- A result is only made larger, not smaller, so a test that checks only an upper limit looks better than it is.
- Functions compiled with numba and code outside Python are listed, not checked.
- Tests that need the network, or that give another answer each time, are left out and listed.

## Related work

The idea of making a scientific result slightly wrong and asking which tests notice goes back to the mutation sensitivity testing of Daniel Hook and Diane Kelly. General mutation testing tools for Python, such as [mutmut](https://pypi.org/project/mutmut/) and [cosmic-ray](https://pypi.org/project/cosmic-ray/), change code and report which changes survive. `howwrong` answers a narrower question that matters for numerical results: how large an error can pass, within a time limit, on one page.

## Licence

Apache-2.0
