---
tags: [theta-mode]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

/theta-mode plan this change in `eval-widgets` and don't ask questions: first add `load(path)` to grid.py, which reads a CSV of 0/1 cells into rows, then change `draw` to print the loaded rows as ASCII. I put a sample input in ./eval-widgets/data/cells.csv. Write the plan to ./eval-widgets/docs/plans/. Do not push.
