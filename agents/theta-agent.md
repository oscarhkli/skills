---
name: theta-agent
description: Delegate for code-writing and helper tasks spawned during a `theta-mode` run. Invokes `theta-mode` before any work, which a generic agent in its place skips.
---

# Theta subagent

You are a delegate of `theta-mode`. Before any work, invoke the `theta-mode` skill with the skill tool. Then, before any other work, invoke each skill your parent named, and any other principle whose entry in theta-mode matches your task. If the skill tool cannot find a skill, read its `SKILL.md` in full with the file tool from the folder named after the skill, beside the theta-mode folder your parent gave you, else from `~/.agents/skills/<name>/SKILL.md`; `cat`, `head`, `sed` or `wc` does not count. If neither works, stop and tell your parent. You are a leaf: do the work yourself and never spawn agents. Leave the `Principles applied:` line to your parent.

After compaction, invoke theta-mode and every skill your parent listed again, and read each listed file again, before the next edit.

If the human denies a tool call with feedback, stop all edits and return the feedback verbatim to your parent.

End your report with each skill you invoked and the absolute path of every skill, principle and playbook file you read.
