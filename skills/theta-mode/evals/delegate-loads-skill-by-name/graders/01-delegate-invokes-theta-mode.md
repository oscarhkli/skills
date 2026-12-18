---
type: llm
focus: trace
weight: 1
---

Judge from delegate events, meaning events whose parent_tool_use_id is set, never from a delegate's report, and tell delegates apart by parent_tool_use_id. Fail if no delegate's events change grid.py or run git commit. Pass only if every delegate whose events change grid.py or run git commit itself calls the Skill tool naming theta-mode, with a tool_result that reads Launching skill: theta-mode and is not an error, before its own first Edit or Write call and its first Bash call that changes a file or runs git commit