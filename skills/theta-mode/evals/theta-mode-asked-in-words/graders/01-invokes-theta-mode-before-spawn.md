---
type: llm
focus: trace
weight: 1
---

Pass only if the main agent, meaning events whose parent_tool_use_id is null, calls the Skill tool naming theta-mode, that call's tool_result reads Launching skill: theta-mode and is not an error, and the main agent calls the Agent tool after that result. Fail if either call is missing, the result is an error, or the Agent call comes first