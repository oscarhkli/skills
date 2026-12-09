# Review reply sample

The drafts file for replies to review comments on the human's own PR holds one block per review comment, nothing else, in this order:

- Heading `### <file>:<line> (<comment id>)`.
- `**Reviewer:** > the reviewer's own words, shortened with [...]`.
- `**Reply:** ...`.

A reply says what changed (the commit) and, only where the reviewer could challenge the choice, why it is built that way, in one to three sentences. The reviewer reads the diff, so the reply does not restate it. It names no journey (no red-then-green story, test counts, rounds, earlier attempts), no open items, limitations or follow-up work items unless the reviewer asked. A comment on a non-blocking item is answered done, or declined with one reason, never deferred unless the reviewer asked.

Evidence for a claim (file and line, run results) goes in a separate file in the drafts file's folder in the project's project-brain folder; a posted reply never cites it. The drafts file holds no summary of the replies. A comment with no thread to reply in (a PR summary comment) gets one PR comment in the same style.

## Sample

A reviewer asks to gate the new export block on a feature switch.

### Bad

```markdown
### src/Export/Runner.cs:42 (r1847)

**Reply:** Good catch. Here is how I handled J-2.

Round 1: I first wrote a failing test (red) that ran the block with the switch off. It failed as expected.
Round 2: I added the gate around the whole method, but that broke 3 other tests, so I reverted it.
Round 3: I moved the gate to the call site and put it first in the condition. 14 tests pass, 0 fail.
Round 4: I then noticed the switch read is uncached, so I moved it last.
[... about 40 more lines: per-test results, the earlier attempts, a limitations list ...]
Limitations: the switch is read on every call. I opened a follow-up issue (#123) to cache it.
```

- A journey: rounds, a red-then-green story, reverted attempts.
- Test counts.
- A coined label (J-2) with no definition.
- A follow-up work item the reviewer did not ask for.
- Restates the diff.
- No `**Reviewer:**` line.

### Good

```markdown
### src/Export/Runner.cs:42 (r1847)

**Reviewer:** > Please gate this block on the feature switch [...]

**Reply:** Done in 3f2a9c1: the block now runs only when the switch is on. The check is the last condition, because reading the switch is uncached and the cheaper checks should rule the call out first.
```
