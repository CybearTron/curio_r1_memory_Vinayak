# Development log

Copy this to `DEVLOG.md`. Write one dated entry for every day you work. A few lines is enough.

## 2026-12-21
- Did: 
    - Read the task PDF and reading list. Picked Track 1 (Memory).
    - Installed Python, Git and VS Code; made a GitHub account and the repo curio_r1_memory_Vinayak.
    - Ran smoke_test.py (all good) and starter/run_demos.py: all 8 demos say not_implemented, as expected.
    - Read the data files and learned the two memory layers: prior experiences (other houses) vs current run (this house).
    - Set up DEVLOG.md, DECISIONS.md, agent/SETUP.md and the agent's rules file.
- Broke / got stuck on:
    - Made Claude export its chats to some chat.md but then realized the task asks for raw imports, so I used the agent/logs for it.
    - git push was rejected: GitHub repo and local folder had separate histories.
  Fixed with git pull --allow-unrelated-histories, then pushed. Only use Git from the inner kit folder now.

- Next:
  - Day 1: implement retrieve() and check demos 1 and 6 against the task guide.
    Then the diary functions (demos 2, 3, 5).

## 2026-12-23
- Did:
  - Task 1: retrieve() written by agent. Verified myself: demo 1 gives exp_003 (11), exp_013 (9), exp_019 (7),
    re-scored exp_013 by hand. Demo 6 (garage) gives [] — no note mentions garage or car, max score 2.
    Also checked q2 (exp_022 first) and q4 (exp_008 first), which aren't in run_demos.
  - Task 2: diary functions written. Verified demos 2, 3, 5 against my own trace of the diary file:
    one failure (step 4), route L0 L1 L3 L5 L4 L7 L4.
  - Checked all 14 stored door beliefs against both diary files. Correct.
- Broke / got stuck on:
  - Agent added an unrequested rule (mission words alone can't match). Kept it, but asked for its own
    on/off switch so the ablation tests one thing at a time.
  - Failure candidate #1: exp_019 says the detector called a cup a "mug". Exact word matching
    gives it no object points, so synonyms are missed.
  - Failure candidate #2: same physical door stored twice (S of L4 / N of L1). In run 2 memory
    holds 'open' and 'locked' for one door at once.
- Next:
  - Task 3: get_context() and conflicts (demos 4 and 7). Then Task 4: consolidate() (demo 8).