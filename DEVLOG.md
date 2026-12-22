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
