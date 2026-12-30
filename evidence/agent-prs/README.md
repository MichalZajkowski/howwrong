# The check on two pull requests that an agent wrote

pythermalcomfort lets an agent work through a list of approved issues, one pull request for each. On 30 December 2026, 19 pull requests of `claude[bot]` were open there with the label "ai: unreviewed" (602 and 609 to 626, see [`evidence/pulls`](../pulls)). Going by their titles, most of them change documentation, input checks or types. Two add or change a formula, and we ran `howwrong check` on these two.

| Pull request | What it does | Smallest error that its tests notice | Planted mistakes noticed | Tests that calculate the expected value with the code's own formula | Time |
|---|---|---:|---:|---|---:|
| [626](https://github.com/pythermalcomfort/pythermalcomfort/pull/626) | New function: mean radiant temperature from the temperatures of the surfaces around a person | 0.1% | 9 of 9 | none | 25 s |
| [623](https://github.com/pythermalcomfort/pythermalcomfort/pull/623) | Changed formula: upper comfort limits at higher air speed | 0.1% | 10 of 10 | `test_cooling_effect_is_applied_per_band`, `test_cooling_effect_steps_where_band_upper_limit_crosses_25` | 52 s |

**What this tells a maintainer.** The tests of both are strict: an error of 0.1% in the result would not pass. In 623, two new tests calculate the expected value with `0.31 * t + 17.8`, which is also the line in the code. That is not a mistake. It means that these two tests cannot say whether 0.31 and 17.8 are right, so a person should compare the two numbers with the standard. The pages: [626](pr626.md), [623](pr623.md).

**What it does not tell.** Whether the pull requests are right. We did not review them, and we did not contact the project about them before this page was written.

**How it was done.** We took version 4.9.1 from PyPI, copied the changes of each pull request by hand from its public page, and ran the command below. All tests of the two files pass (27 and 30). Descriptions inside the code were shortened.

```
howwrong check pythermalcomfort --only pythermalcomfort.models.adaptive_ashrae:adaptive_ashrae --tests tests/test_adaptive_ashrae.py --mistakes 10
```

pythermalcomfort is published by its authors under the MIT licence. The pull requests may have changed since.
