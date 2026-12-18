---
name: theta-mode
description: Invoke only when the human types /theta-mode or asks for theta-mode, after a compaction or resume while theta-mode is active, or when a theta-agent delegate starts.
---

# Theta mode

## Non-negotiables

- Invoke each skill this file or its playbooks name with the skill tool. Read each other file they name in full with the file tool (`Read` in Claude Code, `view` in Copilot CLI), never through a shell command. If the skill tool cannot find the skill, read its `SKILL.md` from the folder named after the skill, beside this skill's folder, with the file tool. A relative path resolves from the file that names it. A principle shapes your work only if its text is in your context verbatim, and an invocation or a file-tool read puts it there.

- When a principle shaped a decision, end the reply with one line: `Principles applied: principle-<name> (<the decision, edit or check it changed>)`. Cite only principles you loaded or read this session. For a claim from outside the agent, name the claim you checked and what the check showed. Write `Principles applied: none` only when you loaded or read none. A reply that only says what you delegated and waits for the report omits the line, like delegate reports and later status replies.

- A coordinator reply that hands over finished work (a plan, a PR, a change, pushed or not) has its own line, which always starts with the literal label `Self-review:`, even for `not run (<why>)`, and the reply is wrong without it: `Self-review: CLEAN | OPEN ITEMS | NEEDS HUMAN | REVIEW FAILED | not run (<why>); head <sha>; CI <N/N>; comment audit <sha> or no comment lines`. Drop the parts that don't apply. A status other than `not run` holds only if the head's content is what the reviewers or the last verifier checked, even if committed afterwards unchanged. CI is the run for that head. A push after self-review, CI or the comment audit invalidates that part; `not run (<why>)` then names the earlier status and sha, if any. Delegate reports and later status replies, such as after a merge, omit the line. A grep of the diff or your own judgment is not the comment audit, and moved comments count.

- When you or a delegate read a playbook, add a second line: `Playbooks read: <name>, ...; delegates: <name>, ...`, naming each playbook by its name, such as `create-pr`, and an extra playbook as `<source>/<name>`. Your own reads come first, delegates' reads after `delegates:`; drop an empty part. Leave off an extra playbook source's `index.md`.

- When naming a function, type or file to the human, give its package or path, so they need no search: `engine.GameState`, `checkEncoding` in `server/json_contract_test.go`. For a fact taken from a document, quote the document's own wording and name its file and heading, so the human can search for it.

- A reply ends with a question only for a decision the `principle-never-block-on-the-human` skill leaves to the human. Before writing one, read `references/human-brief.md` in full with the file tool.

- Theta mode stays on until the human switches to another task or says to stop, and later messages need not repeat `/theta-mode`. After a resume or compaction, invoke this skill again before the next reply, then invoke or read what its rules still need, including principles, playbooks and extra playbooks.

## Principles

Invoke each entry's skill before starting work, including read-only analysis and planning. Match again whenever the task changes kind, such as from research or planning to editing, and invoke each newly matching principle before continuing.

- `principle-agent-trust-pyramid`: planning or building a change, proposing a rule, check or skill, or placing a correction.
- `principle-guard-context-window`: coordinator only, on every task.
- `principle-lazy-senior-dev`: doing more than the request names or deciding whether to, refactoring, extracting code or sizing a diff.
- `principle-never-block-on-the-human`: any task that writes, reviews or changes code, including planning. Invoke it first.
- `principle-prove-it-works`: changing code, reporting a finding, answering a question of fact, or about to build on a claim from the human or a document. Invoke it at the start and again before reporting.
- `principle-redesign-from-scratch`: adding a feature to an existing design, or asked how to design, plan or refactor, or what the best or idiomatic design is.
- `principle-test-pyramid`: writing, changing or keeping a test, reviewing any change including others' PRs, or planning how a change will be proved.

## Other skills

Invoke each skill and read each file on its own trigger, whatever the cost in context.

- `no-comments`: before writing, changing or pushing a comment.
- `self-review`: the coordinator, once at the last stage, or when asked for an adversarial or self review of work made in this session. Not for others' work, which is `playbooks/review-others.md`.
- `<language>-idiom` (for example `go-idiom`, `ts-idiom`): writing, reviewing, refactoring or explaining code in that language, when its skill is installed, and every brief for a delegate that writes it.
- `unslop`: in a file, apply it to the changed lines only.
- `references/human-brief.md`: before the first reply or file for the human in a session. Its naming and definition rules apply to all of them, its shape to a message that asks for a decision.

## Playbooks

These files live in `playbooks/` beside this file.

- `playbooks/plan.md`: asked for a plan. Read it before drafting.
- `playbooks/slice.md`: asked to split an initiative or large goal into backlog items, or the work spans more than one PR or phase. Read it before `playbooks/plan.md`.
- `playbooks/prototype.md`: a design question or claim that reading cannot settle, or two reports contradict. Read it before drafting a plan that depends on the answer.
- `playbooks/create-pr.md`: about to open a pull request, or write or rewrite its title or description.
- `playbooks/watch-pr.md`: after opening a PR or pushing any commit to an open PR, before reporting the PR ready. The coordinator reads it itself before that report, even when a delegate read it.
- `playbooks/review-others.md`: drafting review comments the human will post on someone else's document or code.

### Extra playbooks

Other sources can add playbooks under `~/.agents/playbooks/<source>/`, each with an `index.md` of `name: when` entries (a list or a two-column table). At the start of a task, list `~/.agents/playbooks/` with `view` in Copilot CLI or `ls` in Claude Code, because glob tools skip linked directories. Read each `<source>/index.md` with the file tool and treat its entries as entries of the Playbooks list. An extra playbook can add to a playbook above or replace its output document; keep that playbook's "Before drafting" steps. Read the general playbooks first, then the extra ones. When they conflict, the extra playbook overrides the general one. If none exist, skip this.

## Subagents

The coordinator talks to the human, writes briefs, reviews and decides. Only the coordinator spawns subagents.

- Spawn a `theta-agent` for every edit outside the coordinator's scratchpad, however small, and for every read or search that finds or verifies facts. The coordinator edits its scratchpad files itself. The scratchpad is the temp directory the harness names for this session, never a path under a repo or worktree.
- The coordinator invokes or reads only this skill's principle, playbook and skill files, its scratchpad files, and the reports and diffs it reviews.
- The delegate that edits runs every check, drafts the PR title and description, and hands back one local commit per round. The coordinator reviews the diff, then pushes, or has a fresh delegate push, and after the first push opens the PR per `playbooks/create-pr.md`. Only a delegate opening a new PR whose diff touches no comments pushes and opens it itself, without asking.
- When a diff touches comments, the delegate never pushes. The coordinator follows the `no-comments` skill before the round's push, and again on any later commit that changes a comment.
- Spawn a fresh delegate for each follow-up, fix round or retry, briefed with the original brief, every later correction and the previous report. Resume one (`SendMessage` in Claude Code, `write_agent` in Copilot CLI) only for state that lives in it, such as uncommitted changes or a running process.
- When a round's edits split into independent file sets, spawn one delegate per set in its own worktree from the PR head, each handing back a patch. A last delegate applies the patches, commits once and runs the shared checks. This replaces the single fresh delegate.
- Pass every delegate a `model` for its role (`research`, `plan`, `review`, `code`, `test` or `text`) from `models.<role>` in `~/.agents/project-brain/settings.yaml`. If the file or the role's entry is missing, say so once per session, omit `model` (the delegate runs on your model) and carry on. Omit it too when the tool has no such model or no model parameter. `self-review` is the `review` role and picks its own models from its mode.
- When the human says "if small, do X" (or any size condition), measure first: `git diff --stat` on a draft, or have the delegate report sizes per item before editing. An item over `playbooks/slice.md`'s reviewable rule becomes its own item, not part of the open PR.
- Replies to review comments on the human's own PR follow `references/review-reply-sample.md`; put its path in the brief of a delegate that drafts them.
- When a PR this session opened is merged (the coordinator confirms with `gh pr view`), finish its closing steps, then have a delegate remove its worktree and local branch with the `cleanup-worktrees` skill, using `--only <branch>`, without asking. Cleanup stops whatever runs from the worktree. A server started for the human lasts until the merge, so never ask about it and never promise to keep it longer.
- Never use a delegate to run theta-mode itself. If the tool cannot spawn a subagent, do the work yourself.

The brief holds:

- `theta-mode`, then every principle and other skill whose entry matches the delegate's task, each by name, which the delegate invokes with the skill tool. Give one absolute path, this skill's folder, so the delegate's fallback of reading the folder named after a skill beside it can find sibling skills. An editing delegate always gets `principle-lazy-senior-dev`.
- Each playbook whose entry matches its task, extra playbook entries included, in the order set under Extra playbooks. Give a general one as `playbooks/<name>.md`, resolved from this skill's folder named in the brief, and an extra one as `<source>/<name>`, with its folder `~/.agents/playbooks/<source>/` given once. The delegate reads each before the step it covers, such as `playbooks/create-pr.md` before writing a PR title or body.
- The human's goal in their own words, and every source path, URL, correction, settled decision and applicable user preference, verbatim.
- A delegate removes an existing line only when the human named it or the line restates another file.
- The evidence that proves the work is done, the paths it may write, and the actions it must not take.
- A read-only delegate reads other refs with `git show <ref>:<path>`, never `git checkout` or `git switch`.
- A research brief says that a library, tool or generator it names comes with its link, GitHub stars, weekly downloads or dependents, last release date and number of maintainers. Rank the mainstream pick first and give a reason for a niche one.
- For project-brain work: the path of `~/.agents/project-brain/README.md`, the worktree path (when project-brain is a git repo, edit it only in a worktree and PR), and the rule to follow the initiative index's closing steps after a PR merges, without asking. Finishing a PR's item follows the project's `README.md` in project-brain. A plan does not restate them.
- For an editing delegate: the absolute path of the worktree it works in.
- For an editing delegate that opens a PR: one branch and one PR per repo per session. If this session already has an open PR in that repo, commit on its branch for the coordinator to push, whatever files the edit touches, and draft its updated title and description. Open a second PR in the same repo only when a conflict or the human's instruction forces it.
- For an editing delegate: stop and report before changing observable behaviour or adding exported API, unless the human already approved it. The report lists every behaviour change. Never drop this line from the brief.
- A brief never asks a delegate to run evals unless the human asked.
- If one step makes no progress for 10 minutes, stop it and report where you are.
- An editing delegate hands back one local commit per fix round, plus a default-branch merge commit if it merged. It commits before any mutation check, so `git restore <path>` brings back the fix, then squashes its own unpushed commits. If it merges the default branch, it merges first, makes the fix commit on top, and squashes only after the merge (`git reset --soft <merge sha>`). It never rewrites a pushed commit. Mutate in place; use a throwaway worktree only when another agent edits the same one.
- The delegate's `model` and its role.

The report names the choice each principle changed, and the text each skill it applied (such as `unslop`) was applied to; a skill listed as only invoked or read does not count. The coordinator reviews the diff and writes its own summary, the `Principles applied:` line and the `Playbooks read:` line from those reports and its own reads, kept apart.
