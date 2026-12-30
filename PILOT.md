# Pilot protocol, draft 0.2 (December 2026)

Three research groups try the instruction, the check and the template on their own code, for eight weeks each, between mid-May and the end of July 2027. This is a draft. Each group can change it before it starts. After that it is frozen and published with its date.

## Who can take part

A group that maintains a Python package or a shared analysis repository with pytest, and uses a coding agent for at least some of its pull requests.

How many pull requests can we expect? We counted what was merged in the eight weeks to 29 December 2026:

| Project | Merged | Changed both code and tests |
|---|---:|---:|
| [statsmodels/statsmodels](https://github.com/statsmodels/statsmodels) | at least 100 | at least 72 |
| [PyLops/pylops](https://github.com/PyLops/pylops) | 48 | 27 |
| [pvlib/pvlib-python](https://github.com/pvlib/pvlib-python) | 37 | 18 |
| [pythermalcomfort/pythermalcomfort](https://github.com/pythermalcomfort/pythermalcomfort) | 24 | 14 |
| [clawpack/geoclaw](https://github.com/clawpack/geoclaw) | 29 | 15 |
| [pyet-org/pyet](https://github.com/pyet-org/pyet) | 4 | 3 |

The lists are in [`evidence/pulls`](evidence/pulls). Not every one of these changes a formula, so this is an upper limit. Without the releases that only collect other pull requests PyLops has 26 and pythermalcomfort 11. We read the 55 of PyLops, pvlib and pythermalcomfort: 13 corrected a wrong number, and 23 changed a special case or an error message ([`evidence/corrected`](evidence/corrected)).

## What a group does

| When | What | Time for the group |
|---|---|---|
| Before the start | The group installs the toolkit alone while I watch and say nothing. That tests our goal: a first report within 30 minutes. Then we fill in the template for two functions together | 1 hour |
| Weeks 1 to 8 | Work as usual. For each warning a maintainer answers with one word in the pull request: `right`, `question` or `false` | a few minutes for each warning |
| Every two weeks | A call: what helped, what was in the way, what I should change | 30 minutes |
| After week 8 | The group decides what stays switched on. A last call about the reasons | 30 minutes |
| End of September | I ask once which parts are still in use | 5 minutes |

Together this is about an hour every two weeks. A group can switch off any part, or stop, at any time. That is a result too.

## What the words mean

- **Suitable pull request:** it changes numerical code of the package.
- **Warning:** a failing test, a line in the report or a sentence in the pull request text that asks a person to look.
- **False alarm:** a warning that a maintainer answers with `false`.
- **Improvement:** a test, an expected value or a description that a maintainer calls better than before because of the toolkit.

The maintainers decide all of this, not the tool and not I.

## What we record

- Every suitable pull request, also those where the toolkit was not used, and why not
- Did an agent write code or tests? Were the instruction and the template used? Did the check run, and how long did it take?
- For each changed function: the smallest error that the tests notice, before and after the pull request
- Every warning, the one-word answer, and the minutes spent on it (the maintainer's own estimate)
- The minutes spent on each filled template
- Every improvement

The records name pull requests, not people. The group reads its part before it is published and can take out quotes. The rest is published under CC0, also when it looks bad for the toolkit.

## What counts as success

Fixed before the first group starts:

1. At least two groups still use a part of the toolkit at the end of September 2027, two months after my help ended.
2. A maintainer in each of these two groups confirms at least three improvements.
3. At most one pull request in ten brought a false alarm.

The report answers all three either way and gives the counts for each group. A few dozen pull requests are too few for exact percentages.

## If something does not go as planned

- **Fewer than eight suitable pull requests in a group.** We add merged ones from the months before, with the code and tests as they were then, and count them separately.
- **Too many false alarms.** The group switches off the part that causes them. I look for the reason, repair it, and we note the date of the change.
- **Fewer than three groups by 15 May 2027, or a group that cannot take money.** The money for each of them pays for five sessions of two hours, as described below.
- **Fewer than two groups.** I also ask ten packages whether they want one pull request with tests made this way, and count how many are merged. I open it only where the maintainers say yes. This shows whether they accept such tests, not whether they would keep using the toolkit.

## Paid sessions with merged pull requests

1. A script lists the pull requests merged since January 2026 in a package that the person knows and that changed both numerical code and tests. It draws them at random. The list is published before the first session.
2. Before the session, an agent writes the tests for these pull requests again with the toolkit, on the code as it was then. It does not see the tests that were merged.
3. In the session a maintainer or research software engineer goes through the warnings, answers each with `right`, `question` or `false`, and says for each new test whether they would merge it. I take the time and do not argue.
4. We also compare the smallest error that the merged tests and the new tests notice.

This shows which warnings people accept and what they cost. It does not show whether a group keeps the toolkit in daily work, and the report will say so.

## Money

The budget has USD 1,000 for each group, as a fee to a person or a donation to the project, for example through its sponsor page. We agree on the way before the start, so that nobody has to go through a university contract for it. A university team can also take part without money and without a contract, through pull requests alone. Extra AI fees that the pilot causes are refunded, up to USD 200 for each group.

This page is a plan and not an offer. Without the grant there is no pilot and no payment. With it, we first agree on everything in writing.
