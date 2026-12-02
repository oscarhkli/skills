# Slice playbook

Turns an initiative (a large goal) into backlog items before any implementation plan exists. An initiative is work that splits into independently shippable pieces, each worth its own row. A backlog item in an initiative starts as a brief. Its plan comes later, in `plan.md`'s shape.

## Choose the strategy

Pick by what the goal needs. Mix them across the backlog items of one initiative.

| Goal | Strategy |
| --- | --- |
| A user-visible capability ships | Vertical slice. The default. Each backlog item cuts through every layer it needs and changes behaviour someone can see. |
| Code must change first with no behaviour change (a refactor, a seam, a shared type) | Kind improvement or debt. It must name the next backlog item that uses it. Without one, drop it. |
| Replacing an existing path | Expand then contract (branch by abstraction). Add the new path beside the old one, switch the callers, then delete the old one in one final backlog item that holds all the deletion-only work. |
| Unfinished work must be deployed before it is ready | Feature flag. If nothing deployed consumes the work, skip the flag. |
| The breakdown depends on a design question that reading cannot settle, such as a state machine or concurrency | Prototype first. Read `prototype.md`, and slice after the answer. |

## Rules

- Independently deployable: after each backlog item, everything is green and existing callers still work.
- One problem per backlog item. A backlog item that closes two splits, and two backlog items that close one merge, unless one is an enabler (a backlog item of Kind improvement that names its consumer). Exception: keep several related problems together when splitting leaves neither deployable or reviewable alone.
- Size is a balance. Each backlog item is independently developable, testable and deployable. In theory, cut as small as possible. In practice each backlog item carries fixed review and merge overhead, so merge neighbouring backlog items until the overhead is acceptable and the diff stays reviewable.
- Reviewable means the reviewer's cognitive load, not line count. Files, layers and behaviour changes to hold in mind at once are signals, with no hard limit. A critical file, one that changes behaviour, weighs more than a mechanical one, and a long list of one kind of mechanical edit is fine. Do not split a change only because it touches many files when most edits are one mechanical kind (a rename, a signature that only propagates) that the compiler and the existing tests check. Keep it in one PR and list the files that carry the behaviour in the PR description. If a backlog item's plan or implementation outgrows one reviewable change, re-slice it and look for two problems in it.
- Once a backlog item's plan lists its files, each file, finding or task belongs to exactly one backlog item. Check by listing every owner and finding no gaps or overlaps. Two backlog items editing the same file is a dependency; record it.
- Put shared prerequisites, such as a type, helper or test fixture several backlog items need, in their own first backlog item.
- Material several backlog items share, such as investigation notes or decisions, belongs to the initiative that spans them. Each item links to it instead of copying it.
- Docs travel with the backlog item that makes them false. There is no separate docs backlog item.

## A backlog item in an initiative starts as a brief

A brief says what and why. It adds a how only for a non-obvious technical constraint a planner could not find from the code. `plan.md` owns the how: files, tests and steps. It holds:

- The problem it closes.
- The behaviour change for each consumer (browser, CLI, API, other services), or "none, Kind improvement".
- The proving test, described by what it shows, and whether it can fail. A proof that depends on randomness or a long multi-round run must first be shown deterministic, or moved to a lower layer.
- What it assumes from earlier backlog items.
- A link to the index's Closing steps.

## Just in time

- Write a backlog item's implementation plan (owned by `plan.md`) when that backlog item is next to start, after the backlog items it depends on have merged. Later backlog items stay briefs.
- After each merge, re-read the remaining briefs against what shipped. Fix their assumptions before planning the next backlog item.

## Index (README)

One README next to the briefs and plans holds:

- The index opens with the merge-order tree (plain text or mermaid), then one line per backlog item, naming it by title in words, not only its ID.
- Goal and why the work is split, at most 10 lines.
- A table: backlog item, scope, depends on, can run in parallel with, owner agent.
- The merge order, and why each dependency exists.
- Shared files and the backlog item that owns each edit.
- Counts that must reconcile, such as findings per backlog item summing to the total.
- Kickoff: the one-line prompt that starts a backlog item, so the human does not retype context. Each backlog item plan's Context supplies the rest once it is written.
- Closing steps: what the agent does without asking after each PR merges and after the last one: status, backlog bookkeeping, index updates, and refreshing the deferred and decision sections of every remaining backlog item's PR (delete the settled ones). Backlog items and plans link here instead of repeating it.

## Dependencies and concurrency

- Before presenting backlog items, list the other backlog items and open PRs that touch the same files, and put the resulting order in the index.
- Work that splits into independently shippable pieces becomes an initiative with its own ID (`IN-NNN` in project-brain). Register it first, per the project's `README.md`, before drafting the plan.
- A backlog item starts from the default branch plus the backlog items it depends on. Say which, by name.
- Backlog items with no dependency between them run concurrently. Each agent builds its backlog item in its own worktree and edits only the files the backlog item owns.
- When a dependency merges after a backlog item has started, rebase and rerun the backlog item's verification.
- Each backlog item's verification passes on its own branch, without the other backlog items.

## Keeping backlog items current

- When a backlog item changes something its dependents rely on, such as a name, a signature, a file owner or a decision, spawn one `theta-agent` per affected dependent. Each updates that backlog item's brief, or its plan if one exists, and its row in the index. Then rerun the index check.
- A PR comment lists open deferred items and open decisions only. Fixed gaps go in the PR summary.
- Update a branch only for the backlog item the human reviews next, since each update reruns CI.

## Checking

- A `theta-agent` checks the index against the backlog item briefs: every backlog item listed once, dependencies symmetric, counts reconciled, no file owned twice.
- Present the index and the backlog item briefs together, and wait. Plans come when a backlog item starts.

## Output

- For the human: the index.
- For the agent that plans a backlog item: that backlog item's brief. It reads only its own brief and the backlog items it depends on.
