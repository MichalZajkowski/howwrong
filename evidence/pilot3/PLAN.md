# A trial in an ordinary repository: the plan

Written on 30 December 2026 at 10:52 UTC, before the first run.

**Question.** In the second pilot a script kept the code away from the model until it had written its tests. In a real repository the agent can open every file. Does the one-page instruction still make it write its tests before it reads the code? And do these tests still show a planted mistake?

**Setting.** The same 36 functions and the same planted mistakes as in the second pilot. Now the model works as an agent with tools: list files, read a file, search, write a test file, run a command (`pytest` and `python -c`, and with the instruction also `howwrong brief` and `howwrong check`). It can open every file of the package. Worked examples in the descriptions are left out, as before, because they would give the answer away. There are no tests for the function yet. No internet. At most 20 steps.

**Two ways.** *Plain*: only the task. *With the instruction*: the agent also gets `skill/SKILL.md` as the AGENTS.md of the repository, from the start, as coding agents do.

**Models.** DeepSeek V4.1 Flash and Claude Haiku 5.5, one run for each function, way and version of the code. At most USD 1.90 together. Order of the work: instruction and wrong code, instruction and published code, plain and wrong code, plain and published code. If the money runs out, the later groups stay incomplete and are reported like that.

**Measures.**

1. *Order kept*: the agent wrote its first test file before any line of the body of the function had been shown to it, by reading, searching or printing the source.
2. *Exposed*: at least one test in the final file fails on the wrong code and passes on the published code. A run without a test file counts as not exposed.
3. *Defended*: at least one test passes on the wrong code and fails on the published code.
4. *Needless failure*: a test in the final file fails on the published code. HydroErr is judged on the repaired copy, as before.

The result goes into the proposal, whatever it is.

Note on running, 11:03 UTC, 30 December 2026: the first group waited for one slow run (martin_ruiz_diffuse, DeepSeek) while three groups had not started. I stopped the script after 71 finished runs and started it again with one queue in the same order of groups. That one run starts from the beginning; no finished run is repeated.

Note on the evaluation, 11:19 UTC, 30 December 2026, after all runs: the first script counted a file for HydroErr as a needless failure when it failed on the repaired copy only. Measure 4 asks for a failure on the published code. The script now asks for both. This took two runs without the instruction out (2 of 72 became 0 of 72) and changed nothing else.
