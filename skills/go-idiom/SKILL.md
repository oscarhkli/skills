---
name: go-idiom
description: Use when writing, reviewing or refactoring Go code or Go tests, for the style rules no linter enforces.
---

# Go Idiom

## Tests

- Use table-driven tests, unless only 1-3 cases are foreseeable.
- Do not test trivial wrappers or getters, stdlib behaviour, call-sequence assertions ("called once"), or anything written only to raise coverage.
- Use no assertion libraries. Write case-literal fields in the struct's declaration order. Test one behaviour per test.
- Expected values are literals, never computed with the code under test, because such a test passes by construction.

## Slices

- A nil slice is the empty slice inside a program ([Code Review Comments](https://go.dev/wiki/CodeReviewComments#declaring-empty-slices)).
- `slices.Collect` yields `nil` for an empty sequence. `slices.AppendSeq` onto a made slice does not.

## Naming

- Initialisms keep their case whole: `unitID`, not `uID` ([Initialisms](https://go.dev/wiki/CodeReviewComments#initialisms)).
- In a tight scope, shorten to one register: a single letter tied to the type (`u`, `m`, `gs`) or the full word.
- Qualify an ID by prefixing the noun (`validUnitID`), never by abbreviating the noun to its initial.
- To settle a naming split, count usages, split by test and production, before concluding.

## Layout

- A type or const with one consumer sits directly above that function.
- Shared types and the file's core type cluster near the top of the file.
