# Slice playbook

Turns an initiative (a large goal) into backlog items before any implementation plan exists. An initiative is work that splits into independently shippable pieces. A backlog item in an initiative starts as a brief. Its plan comes later, in `plan.md`'s shape.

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
- Each finding or task belongs to exactly one backlog item. Record a file conflict between backlog items only when it forces an order, as an arrow in the index's merge order.
- Put shared prerequisites, such as a type, helper or test fixture several backlog items need, in their own first backlog item.
- Material several backlog items share, such as investigation notes or decisions, belongs to the initiative that spans them. Each item links to it instead of copying it.
- Docs travel with the backlog item that makes them false. There is no separate docs backlog item.

## Agree the slice first

- The slice is your own output, shown before any delegate is spawned to write briefs. Draft it from the request, using a read-only delegate first if you need facts from the code. Then send a chat message with the merge order as a mermaid flowchart, a reason on each arrow, and, per backlog item, the behaviour changes it delivers. Without pre-approval, wait for the human's reply. Then brief the delegate with that slice.
- Do this even when the human pre-approved the slice or is unavailable. Pre-approval only means you do not wait for a reply after showing it.
- A backlog item that lists several independent behaviour changes is a split candidate.

## A backlog item in an initiative starts as a brief

A brief is the backlog entry's lead, and the fields below apply to every backlog item, initiative member or not. It says what and why. It adds a how only for a non-obvious technical constraint a planner could not find from the code. `plan.md` owns the how: files, tests and steps. It holds:

- The problem it closes and why, as a `## Goal`.
- One `Behaviour change:` line per consumer (browser, CLI, API, other services), or "none, Kind improvement".
- The proving test, described by what it shows, and whether it can fail. A proof that depends on randomness or a long multi-round run must first be shown deterministic, or moved to a lower layer.
- What it assumes from earlier backlog items.
- A link to the index's Closing steps.

## Just in time

- Write a backlog item's implementation plan (owned by `plan.md`) when that backlog item is next to start, after the backlog items it depends on have merged. Later backlog items stay briefs.
- After each merge, re-read the remaining briefs against what shipped. Fix their assumptions before planning the next backlog item.
- Items that run concurrently are all next: plan them together.

## Index (README)

The initiative's README has the sections of [initiative-index.md](../references/initiative-index.md), a worked sample, and no others. Briefs and plans link to its Closing steps instead of repeating them. The index lists every item's scope in one line each.

## Dependencies and concurrency

- Work that splits into independently shippable pieces becomes an initiative with its own ID (`IN-NNN` in project-brain). Register it first, per the project's `README.md`, before drafting the plan, without asking.
- A backlog item starts from the default branch plus the backlog items it depends on. Say which, by name.
- Backlog items with no dependency between them run concurrently. Each agent builds its backlog item in its own worktree.
- When a dependency merges after a backlog item has started, rebase and rerun the backlog item's verification.
- Each backlog item's verification passes on its own branch, without the other backlog items.

## Keeping backlog items current

- When a backlog item changes something its dependents rely on, such as a name, a signature or a decision, spawn one `theta-agent` per affected dependent. Each updates that backlog item's brief, or its plan if one exists, and the index's merge order. Then rerun the index check.
- An item that needs several PRs and turns messy becomes an initiative at the start, with its members created at slicing time. Never add a PR, a plan or a new backlog item to an item mid-way unless the human asks.
- A leftover a delegate finds inside an item's own scope is fixed in the open PR; name it with a recommendation instead only when `../../principle-never-block-on-the-human/SKILL.md` leaves it to the human. Do not stack a new plan on a closing PR, and do not create a backlog item for it unasked.
- A PR comment lists open deferred items and open decisions only. Fixed gaps go in the PR summary.
- Update a branch only for the backlog item the human reviews next, since each update reruns CI.

## Checking

- One `theta-agent` checks the briefs against the index: every backlog item is in Members and the merge order, and each arrow matches what the briefs assume.
- That check replaces self-review for the slice and its PR. The three-reviewer loop is for implementation plans only.
- Present the index and the backlog item briefs together, and wait. Plans come when a backlog item starts.

## Output

- For the human: the index.
- For the agent that plans a backlog item: that backlog item's brief. It reads only its own brief and the backlog items it depends on.
