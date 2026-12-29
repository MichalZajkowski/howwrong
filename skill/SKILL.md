---
name: independent-tests
description: Write or review tests for research code so that they can show the code is wrong. Use whenever tests are written for functions that compute scientific results, above all when an AI tool also wrote the code.
---

# Tests that can disagree with the code

A test written by reading the code tends to repeat the code, including its mistakes. It passes, and the wrong result stays.

## The rule

The expected value comes from outside the code: a paper, a standard, a worked example, another implementation, or a hand calculation from the published formula. What the function returns today is not evidence.

## Steps

1. **Read the promise, not the code.** Run `howwrong brief package.module.function`. It prints the signature and the description without the code. Without the tool, read only the signature, the description and the sources they cite.
2. **Fill the gaps from the source, not from the code.** You need the formula, the units of every input and output, the valid range and one known value. If the description leaves something out, open the paper or standard it cites. If you cannot open it, use what you know of the published method and write `to confirm` next to the value. Then ask the person about what is still missing and offer `skill/SPEC_TEMPLATE.md`. A gap in one place is no reason to write no tests at all.
3. **Write the expected values before you run anything.** Next to each value, write where it comes from: page, table, equation, or your calculation from the published constants.
4. **Choose inputs that separate a right formula from a wrong one.** One ordinary point, both ends of the valid range, one point in every branch, and one check of units. Values such as 0 and 1 hide many mistakes.
5. **Set the tolerance from the source.** If a table is rounded to 0.1, allow 0.05. Never widen a tolerance to make a test pass.
6. **When a test fails, do not touch the expected value.** Repeat your calculation from the source. If you still disagree with the code, keep the test, leave it failing, and tell the person: function, input, value from the source, value from the code. If you find that your own calculation was wrong, correct it and say so.
7. **Measure.** Run `howwrong check package --changed-since main`. Every function listed under "Results that can be 10% wrong" needs a test that checks a value.

## Never

- Copy an expression or a constant from the code into a test.
- Run the function and paste its output as the expected value.
- Check only that a result is positive, finite or has the right shape, and call the function tested.
- Loosen, skip or delete a test because the code fails it.

## What to hand over

A short table: test, expected value, where the value comes from, passes or fails. List every disagreement with the code first.
