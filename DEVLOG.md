# Development log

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
  - Agent added an unrequested rule (mission words alone can't match). Kept it. Known issue: switching the threshold off also switches this rule off (see DECISIONS.md). Fixed 26 Dec.
  - Failure candidate #1: exp_019 says the detector called a cup a "mug". Exact word matching
    gives it no object points, so synonyms are missed.
  - Failure candidate #2: same physical door stored twice (S of L4 / N of L1). In run 2 memory
    holds 'open' and 'locked' for one door at once.
- Next:
  - Task 3: get_context() and conflicts (demos 4 and 7). Then Task 4: consolidate() (demo 8).


## 2026-12-24 (written up on 26 Dec)
- Did:
  - Task 3: asked the agent to explain the task before coding. It proposed 3 design choices
    (what counts as a conflict, where untried exits come from, what goes in current_run).
    I approved them and added: conflicts work both ways, each conflict shows the old note's house and
    which evidence is newer, the exit the robot came in through is marked inferred (not known),
    and current_run includes objects seen or glimpsed.
  - Demos 4 and 7 ok. Demo 4: conflict exp_001 (N worked) vs step:4 (N of L1 locked); unknowns are
    door E (glimpsed counter, fridge, sink) and door S (inferred, leads back to L0).
    Demo 7: door N of L1 locked (2) -> open (6) -> locked (9), current = step 9; no crash when the
    observation has only location_id.
  - Asked the agent where its conflict check fails. It found exp_010 ("north door was open on a later
    day") tied at score 7 but ranked 4th, so it was never checked. Saved the old output to
    notes/before_fix_demo4.json, then fixed it: conflicts check up to 10 matches
    (CONFLICT_CHECK_K = 10), prior still shows 3. Demo 4 now has two conflicts: exp_001 and exp_010.
  - Task 4: asked for a plan first, then consolidate(). All 8 demos ok.
    Kitchen cue: exp_002 (x3) + exp_022 (x4), no counterexamples, confidence 8/9 = 0.89.
    Cup next to saucer in dining room: exp_003 (x5), counterexample exp_014 (x1), confidence 6/8 = 0.75.
- Broke / got stuck on:
  - Caught an agent mistake: its plan listed exp_019 as found by a scan needing both "cup" and "saucer"
    in visible, but exp_019's visible is ["mug", "saucer"]. The agent admitted it had searched more
    broadly and filtered by hand, treating mug as cup. I decided mug ≠ cup; final code runs the exact rule.
  - Failure #3 (found and fixed): conflict check only looked at the top 3 (exp_010 case).
  - Agent flagged a possible false conflict from exp_012 (a sign mistake, not a door). Not tested yet.
- Next:
  - tests/, metrics, ablation. Then writeup, README, recording, submit.

## 2026-12-26
- Did:
  - Made the threshold and the mission-only rule independent switches. All 8 demos still ok.
    Checked all 4 switch settings on q5 and q4: either safeguard alone keeps the garage empty;
    only with both off does it return exp_001, exp_002, exp_003 (score 2 each).
  - Agent said 4 days of work wasn't committed. Checked git log: everything up to Task 4 was committed
    and pushed; only today's changes were unsaved.
  - Agent wrote 5 tests (all pass); it proved the exp_010 regression test works by putting the old
    bug back temporarily. I wrote test_bathroom_nothing_relevant by hand, following the q4 test. 6/6 pass.
  - metrics.py: 4/4 right first on supplied cases. Ablation: threshold off or mission rule off alone
    changes nothing (they cover for each other); both off -> nothing cases 0/1 (garage returns junk);
    glimpses off -> 3/4 (q2: exp_022 drops to 5 and falls out of the top 3).
- Next:
  - 27 Dec: writeup, README, SETUP, recording, logs check, fresh-clone test, submit.
## 2026-12-27
- Did:
  - Agent drafted writeup.md (design, results, ablation, 4 failures, what next). I checked the
    numbers against the demo, test and metrics output. Failure 3 (exp_012) uses a made-up input.
  - Agent wrote agent/SETUP.md and a new README.md (track, Python version, install, run commands,
    working directory, interface changes, what is incomplete).
  - Found that I had committed an extra copy of the kit (Curio_Recruitment_Kit/, 55 files) by mistake.
    Checked nothing uses it, then removed it with git rm. History still has it.
  - Stopped tracking __pycache__ files; added pytest to requirements.txt.
  - Filled in the model name in AI_USE.md, marked the old DECISIONS.md known issue as fixed.
  - Tested the README commands in a fresh copy: 8/8 demos ok, 6/6 tests pass, metrics table prints.
- Next:
  - Record the screen video, add the link to README.md and agent/SETUP.md, final log export, commit, submit.
