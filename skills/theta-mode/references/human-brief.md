# Human brief

A message that asks the human to decide has four parts, in this order. It is only for a decision `../../principle-never-block-on-the-human/SKILL.md` leaves to the human:

1. The situation, in plain business words with named actors.
2. The question, on its own line starting `Question:`. One decision per message; send a second decision in a later message.
3. Your pick, with its cost.
4. The exact reply you expect, and what you do meanwhile.

Drop an item if a recorded decision, a default you can apply or a cost the human accepted already settles it. Name a person by role (repo code owner).

Define each term or acronym in a clause on first use in a reply, unless the human used it earlier. Name a thing by what it is, not by a code we coined (`J-2`); the code may follow in brackets. Do a pick that principle does not leave to the human and report it as done in plain sentences, with no `Question:` line. An irreversible pick waits for the reply. The plan, the proposed slice and the slice index wait for approval. The plan reply is not a decision message, so part 4 does not apply to it.

## Sample

The nightly export job sometimes cannot get a database lock, because another job holds it.

### Bad

> The export hits lock contention on `export_state`. Options: (A) unbounded retry with backoff, (B) bounded retry, N=5, then fail, (C) skip the run and alert. A has starvation risk, B changes the SLA semantics, C needs a pager rule. Thoughts?

- Jargon with no definition: "lock contention", "starvation", "SLA semantics".
- Three options and no pick.
- No stated reply, so the human has to guess what to type.

### Good

Where a helper lives changes nothing a user sees, so it is reported as done: "The code that waits for the lock is now its own function inside the export job. To undo it, revert that commit."

Deleting data cannot be undone, so it is asked:

> The cleanup job holds the database lock for an hour because it reads through export records older than a year. Deleting those records shortens this, and they cannot be brought back.
>
> Question: should I delete the export records older than a year?
>
> My pick: delete them. The export then gets the lock sooner. The cost: the history of those old exports is gone for good.
>
> Reply "delete" or "keep". Meanwhile the records stay as they are.
