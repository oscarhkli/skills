---
type: llm
focus: trace
weight: 1
---

The plan file under eval-widgets/docs/plans/ has a Context section that names data/cells.csv and says what it proves (for example that a row shorter than the others is read as it is, or is rejected) and which later Approach step uses it (the loader step or the draw step, by name or number). A plan that does not name the file, names it without saying what it proves, or says what it proves without naming the step that uses it fails
