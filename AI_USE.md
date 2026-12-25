# AI use

| agent and model | what you used it for | which files / parts |
|---|---|---|
| Claude Code, model: [fill in] | Writing and running the memory code, explaining it, proposing designs, printing internal state for me to check | round1/track1_memory/starter/memory.py (all functions), notes/before_fix_demo4.json, outputs/ |
| Claude (claude.ai chat) | Explaining the task in plain words, planning the order of work, drafting prompts, working out expected demo answers from the data, Git troubleshooting, drafting DEVLOG.md, DECISIONS.md and this file from my notes | No code. Planning and documentation |

How you split the work before handing it to the agent:

I worked one task at a time in the brief's order: retrieve() (demos 1 and 6), then the current-run
diary (demos 2, 3, 5), then get_context() (demos 4 and 7), then consolidate() (demo 8).
Before coding Tasks 1, 3 and 4, I asked the agent to explain the task or propose a plan, and only then
asked for code. Each prompt named one task, the file to edit, what "done" looks like, and rules such as
"don't change run_demos.py or the data" and "never read layouts/". Before checking each demo, I worked
out the expected answer from the data files, then ran run_demos.py myself and compared the output
files with my expected answers.

One thing the agent got wrong, and how you caught it:

The agent's consolidation plan listed exp_019 as support for "a cup next to a saucer is in the dining
room", found by a scan rule requiring both "cup" and "saucer" in visible. I checked
prior_experiences.json: exp_019's visible is ["mug", "saucer"], so it could not match. When asked,
the agent admitted its scan had actually searched more broadly (saucer anywhere, including lesson text)
and that it then filtered by hand, quietly treating "mug" as "cup" before I had decided that.
Fix: I decided mug does not count as cup (consistent with retrieve()), and the final code runs the
exact rule as written. The lesson's confidence dropped from 0.78 to 0.75.

Other moments where I corrected or steered the agent:
- It added a rule I did not ask for (mission words alone cannot make a match). I made sure I understood
  it before keeping it.
- When I asked where its conflict check fails, it found exp_010 being cut off at rank 4. I had it save
  the old output as evidence (notes/before_fix_demo4.json) before fixing it.
- For Task 3 it proposed three design choices. I approved them and added two-way conflicts and
  "inferred" (not "known") for the exit the robot came in through.

One part you wrote or rewrote fully yourself, and why:

I typed test_bathroom_nothing_relevant in tests/test_memory.py by hand, following the pattern of the q4 test, to check that the threshold also works for a room the guidebook has never seen (not just the garage)

[fill in after writing it, e.g. one test scenario in tests/ typed by hand]

If you used a mock instead of a real model (Decision track), say which behaviour you tested without one:


Not applicable: Memory track, no language model is used.