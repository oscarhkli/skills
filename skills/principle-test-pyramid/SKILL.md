---
name: principle-test-pyramid
description: Put each test at the lowest level that can fail for its claim (unit, integration, end to end), in your own work and in review. Unrelated to where a rule or check goes, which is principle-agent-trust-pyramid.
disable-model-invocation: true
---

# Test Pyramid

The levels, lowest first: unit, integration, end to end. A lower test is faster, steadier and points at the fault.

## Rules

- **Pick the lowest level that can fail for the claim.** Unit for pure logic and edge cases. Integration where the wiring is the risk, such as a database, HTTP or serialisation. End to end only when the UI or a cross-service flow is the risk, and keep those few.
- **Push a test down.** A test above the level its claim needs moves to the lower level.
- **Do not repeat a lower proof.** A higher test does not re-check what a lower one already proves.
- **A missing lower test is a finding.** A claim with no test at its lowest level counts as untested.
- **Rewrite or delete a test that cannot fail for its claim.**
- **In review, name each new test's level and what it would catch.** This holds for your own change and for others' PRs. Flag each violation as a review comment.
- **Report the level of each check in one line.**
