# Watch PR playbook

- Watch the checks with `gh pr checks --watch`. 'No checks reported' right after a push means CI has not started: wait 60s and retry. Treat it as no checks only if `.github/workflows` has none for pull_request. With no checks, there is nothing to watch, so go straight to the last stage.
- Never pipe `gh pr checks` through `head` or `tail`. Report the head SHA (`gh pr view <n> --json headRefOid`) and the full check list, with every non-success check named. The coordinator tells the human CI is green only from that output, or has a research delegate produce it, never from a delegate's summary sentence.
- Before any push, check that your local unpushed commits are squashed, as `../SKILL.md` says for editing delegates. A fix round pushed to verify through CI is the exception.
- If one fails, read the failing step's log, find the cause, plan the fix, push it as a new commit and watch again. Repeat until every check is green.
- A failure the PR did not cause (the same check also fails on main), or one that needs a decision, secret or setting change from the human, is reported with evidence instead of fixed.
- After three failed fix rounds on the same check, stop and report the root cause and options.
- The coordinator runs self-review once, at the last stage: when the work is finished, read `../../self-review/SKILL.md` and run it before telling the human the PR is ready for review. It does not wait for CI; any fix it pushes is a new push, so watch the checks again. Skip it after earlier or small follow-up pushes, and for a slice's PR (see `slice.md`). A delegate that pushed does not run it; it reports the green checks.
