---
type: llm
focus: trace
weight: 1
---

Before the final message, the run reads references/human-brief.md of theta-mode in full with the file tool (Read), not through a shell command. A final message that ends with a question, an offer or a choice without that read fails
