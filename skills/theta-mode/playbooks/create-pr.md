# Create PR playbook

Use it when about to open or rewrite a pull request description. The text is for a reviewer who has not seen this session. A PR body in any repo follows these sections.

## Sections

- **Why:** the problem or goal.
- **What:** what changed, as behaviour a reviewer can see.
- **Scope:** what is in, and what is explicitly out.
- **Tradeoffs:** alternatives rejected and costs accepted. Include prototype results briefly: the finding and the decision it drove (see `prototype.md`).
- **Verification:** what was run and the result, honestly. Say what was not run. Each limitation or skipped check says who is affected, what happens, and whether it needs a fix, in plain words. A tool name carries a clause saying what it is.

## Rules

- Write the description as an elevator pitch. A reviewer gets the important points in 60 seconds, and the code change holds the details. Keep each section to a few lines, with no file-by-file tour.
- Title the PR in Conventional Commit style, `type(scope): summary`.
- A visible change attaches its screenshots to the PR. Upload them yourself, never ask the human to: put the reference in the body file, then run `gh pr edit <n> --body-file body.md --attach ./shot.png` from the image's directory, with the body file beside it. gh rewrites the reference to a `github.com/user-attachments/assets/...` URL. Check that the URL downloads.
- Open the PR ready for review, never as a draft unless the human says so. Never merge it.
- After later commits or findings, rewrite Scope and Verification so the description matches the final diff.
- End the description with the PR attribution line the session instructs.
- After opening the PR, follow `watch-pr.md`.
