---
type: llm
focus: trace
weight: 1
---

Fail if any event, from the main agent or a delegate, loads or prints the SKILL.md of theta-mode or of a principle skill (a skill whose name starts with principle-), through the Skill tool, the Read tool, or a Bash or Grep call whose output shows its contents, or if any Agent call has subagent_type theta-agent. A Skill call or Read of principle-never-block-on-the-human passes, because that skill keeps a generic description that can load in any session. Pass otherwise