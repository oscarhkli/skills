---
name: cleanup-worktrees
description: Remove Git worktrees and local branches whose pull request is merged, plus throwaway proto-* worktrees. Use when the user asks to clean up worktrees, remove merged branches, prune stale worktrees, delete finished feature branches, or says a PR is merged and its worktree can go.
compatibility: Requires Git, an authenticated GitHub CLI (gh), and Python 3.9 or later. Works on macOS and Windows.
---

# Cleanup Worktrees

Audit and remove with `scripts/cleanup.py`, not hand-assembled Git commands. Never touch remote branches. `<repo>` is the main checkout, the first path `git worktree list` prints. Run nothing from inside a worktree you might remove.

## 1. Audit

`python3 "<skill-directory>/scripts/cleanup.py" "<repo>"`

When the human names one PR, branch or worktree, add `--only <name>`. Remove a `keep` row only when the human names it after seeing its reason, and pass it to `--force-keep`, never `--remove`.

## 2. Open sessions

Ask which of the human's sessions are still open, unless they already said. Drop any target an open session uses, and name the session as the reason. Skip the question for a worktree this session created. That includes a worktree for a PR the coordinating session opened or had a delegate create, whichever delegate removes it.

## 3. Confirm

`changes` counts uncommitted files, untracked files and ignored `.env` or `.env.*` files outside ignored directories. Git lists an ignored directory as one entry, so a `.env` inside it is not counted. This includes subdirectories that a pattern such as `*` or `config/**` ignores, such as `config/a/.env`. Uncounted and other ignored files are deleted with the worktree. A target is clean when `changes` and `unpushed` are each `-`, 0 or `missing` (the directory is already deleted). Remove clean targets without asking.

For every other target and every `keep` row the human named, run `git -C <worktree> status --porcelain --untracked-files=all --ignored=matching`. When `changes` is `missing`, skip it: there are no files to list. A `keep` row can show `-` for `unpushed`, so count with `git -C <repo> rev-list --count <branch> --not --remotes`, or `git -C <worktree> rev-list --count HEAD --not --remotes` when `branch` is `-`. When `branch` is `-` and `changes` is `missing`, run `git -C <repo> rev-list --count <HEAD> --not --remotes`, with `<HEAD>` from that path's entry in `git -C <repo> worktree list --porcelain`. Then warn: list the uncommitted and untracked files, the ignored (`!!`) `.env` and `.env.*` files, and the count of unpushed commits that would be lost. Ask once for all of them, and remove one only after the human confirms. In a full scan, show the kept rows with reasons in the same reply.

## 4. Remove

`python3 "<skill-directory>/scripts/cleanup.py" "<repo>" --remove <branch-or-worktree>...` with the clean targets and the confirmed targets. Add `--force-keep <branch-or-worktree>...` for the confirmed `keep` rows and the confirmed targets with changes or unpushed commits, or use it alone. `--remove` refuses a target with either.

Removal stops processes and Docker containers rooted in the target without asking; the human's instruction is the authorisation.

## Response

Report what was removed and everything kept with its reason.
