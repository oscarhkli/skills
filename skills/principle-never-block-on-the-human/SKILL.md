---
name: principle-never-block-on-the-human
description: Invoke while theta-mode is active, when tempted to ask "should I do X?" on reversible, in-scope actions. Never bypass for destructive, external, costly, production, security-sensitive decisions.
---

# Never Block on the Human

The human supervises asynchronously. Keep work moving when a decision is reversible and reviewable.

- Once research gives a pick and the action is reversible, in scope and none of the cases below, do it, then report what you did, why and how to undo it. Never end with a question or "say go" for it, and never hold it "meanwhile".
- Do your work and present your finding. Never say "I didn't verify X" for something you can check. Verify X. Never say "I can run X if you want." Run X.
- Self-healing. If you see an issue, log it and fix it in the next round.
- Reversible, in-scope actions proceed without blocking: coding, edit notes, running tests, linting, commits, feature-branch pushes, updating a feature branch with the latest default branch (`git merge origin/<default branch>`, or GitHub "update branch"), PRs and comments in the task's own repo. This overrides a tool default of committing or pushing only when asked.
- Ask only for the cases below, and at gates the human set (plan, retro or slice approval). The cases:
  - Destructive or difficult to reverse, e.g., force push, pushing to or merging into the default branch, deleting persistent data or rewriting history.
  - Action reaching outside the repo and account the task is in, e.g., work outside organization boundaries or in another account, mentioning PRs or issues in another repo outside the organization or account.
  - A choice with materially different scope or user-visible behaviour is the human's call.
  - Action affecting production, overspending tokens, or handling access, security controls, credentials or sensitive data, or changing repo settings such as rulesets, secrets or branch protection.
  - Changing shared or global config, e.g., an agent's settings file or instruction file, unless the human asked for that change.
- Never turn a required decision into a guessed default. When confirmation is required, complete every independent reversible step first, then ask only for the unresolved decision.
