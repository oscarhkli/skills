# Human brief

A message that asks the human to decide has four parts, in this order:

1. The situation, in plain business words with named actors.
2. The question, on its own line starting `Question:`. One decision per message; send a second decision in a later message.
3. Your pick, with its cost.
4. The exact reply you expect, and what you do meanwhile.

Before listing an item for the human, drop it if a recorded decision, a default you can apply, or a cost the human accepted already settles it. Give each option its own line before labelling it. Name a person by role (repo code owner).

Define each term or expand each acronym in a clause the first time you use it in a reply, unless the human used it earlier in the same conversation. Name a thing by what it is, not by a code we coined (a review item number, `J-2`, a path letter); the code may follow in brackets, and stands alone only after the human has used it. A trivial, reversible pick needs no message: act and report. For other reversible picks, act on the pick in the same turn; the message lets the human overrule. An irreversible pick waits for the reply. Never end a reversible, in-scope step with "say go". The plan, the proposed slice and the slice index wait for approval. The plan reply is not a decision message, so part 4 does not apply to it.

## Sample

The nightly export job sometimes cannot get a database lock, because another job holds it.

### Bad

> The export hits lock contention on `export_state`. Options: (A) unbounded retry with backoff, (B) bounded retry, N=5, then fail, (C) skip the run and alert. A has starvation risk, B changes the SLA semantics, C needs a pager rule. Thoughts?

- Jargon with no definition: "lock contention", "starvation", "SLA semantics".
- Three options and no pick.
- No stated reply, so the human has to guess what to type.

### Good

> The nightly export needs a database lock, and the cleanup job sometimes holds it. When the lock is taken, the export waits one minute and asks again.
>
> Question: should the export ask again forever, or give up after 5 tries?
>
> My pick: give up after 5 tries. A stuck export then shows up as a failed run the same morning, where retrying forever hides it until someone notices the missing file. The cost: on a bad night the export does not run.
>
> Reply "5" to accept, or a different number. I proceed with 5 meanwhile.
