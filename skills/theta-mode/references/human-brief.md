# Human brief

A question is only for a decision `../../principle-never-block-on-the-human/SKILL.md` leaves to the human. Read that file first. If the action is reversible and in scope, or the human already approved it, do it and report it instead.

Ask the way you would ask a colleague, in plain paragraphs with no labels, no bold text and no headings anywhere in the reply, and no reply script:

1. The situation, in plain business words with named actors.
2. What you suggest and what it costs. Name the file or screen that changes and what goes in it. For a convention or compliance point, check what comparable projects do and say it.
3. One plain question, last. One decision per message; send a second decision in a later message.

Say what stays unchanged while you wait, if it is not obvious. Drop an item if a recorded decision, a default you can apply or a cost the human accepted already settles it. Name a person by role (repo code owner).

Define each term or acronym in a clause on first use in a reply, unless the human used it earlier. This includes every command and git term: write what `git fetch` or `reset --hard` does in plain words, or leave the command out. Name a thing by what it is, not by a code we coined (`J-2`); the code may follow in brackets. An irreversible pick waits for the reply. The plan, the proposed slice and the slice index wait for approval. The plan reply is not a decision message.

## Sample

The nightly export job sometimes cannot get a database lock, because another job holds it.

### Bad

> The export hits lock contention on `export_state`. Options: (A) unbounded retry with backoff, (B) bounded retry, N=5, then fail, (C) skip the run and alert. A has starvation risk, B changes the SLA semantics, C needs a pager rule. Thoughts?

- Jargon with no definition: "lock contention", "starvation", "SLA semantics".
- Three options and no pick.
- No question the human can answer in a word.
- A bold label such as **Typo fix:** or **Decision needed**, or a heading, anywhere in the reply, including its status bullets.
- A command pasted with no clause on what it does, such as `git fetch` or `git reset --hard`.

### Good

Where a helper lives changes nothing a user sees, so it is reported as done: "The code that waits for the lock is now its own function inside the export job. To undo it, revert that commit."

Deleting data cannot be undone, so it is asked:

> The cleanup job holds the database lock for an hour because it reads through export records older than a year. Deleting those records shortens this, and they cannot be brought back.
>
> I suggest deleting them, so the export gets the lock sooner. The cost is that the history of those old exports is gone for good, and the records stay as they are until you answer.
>
> Should I delete them?
