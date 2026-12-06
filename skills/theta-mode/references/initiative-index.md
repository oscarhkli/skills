# Initiative index sample

The README of an initiative, filled with an invented example.

- Keep at most 10 lines before the first `##`. A tool in the project may enforce it.
- Use the ID, title and member format that the project's `README.md` in project-brain requires.
- Write Proposal to confirm only while a proposal is open.
- Write out the rules in Out of scope. Do not link to drafts.
- Closing steps hold what this initiative adds. Do not restate the project's `README.md`.
- Keep every member in Members and in the merge order after it ships. Mark done ones with a colour, never delete them. If the plan PR is still open, put the closing steps in it.

```markdown
# IN-001 Export formats

- Goal: let a user download a report as CSV or PDF. Only a printable HTML page exists.
- Split so that each format ships and is reviewed on its own.

## Merge order

An arrow points from an item to the item that needs it.

~~~mermaid
flowchart TD
  M["TD-001 Report model"]
  C["TD-002 CSV download"]
  P["TD-003 PDF download"]
  M -->|"CSV writes rows from the model"| C
  M -->|"PDF lays out the same rows"| P
~~~

## Decisions

- Both formats hold the same columns.
- A report with no rows downloads with headers only.

## Members

- TD-001 Build a report model apart from the HTML page
- TD-002 Download a report as CSV
- TD-003 Download a report as PDF

## Proposal to confirm

- The file name is the report name plus the date. It blocks TD-002's plan.

## Out of scope

- Scheduled exports. The model must still allow a report to be built without a browser request.

## Closing steps

Do these without asking.

- After each member's PR merges
  - Re-read the remaining briefs against what shipped and fix their assumptions and the merge order.
  - Delete settled lines from the deferred and decision sections of the remaining members' open PRs. Done members stay.
- The last member to merge also deletes the export lines in the roadmap.
```
