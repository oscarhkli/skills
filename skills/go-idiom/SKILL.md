---
name: go-idiom
description: Use when writing, reviewing or refactoring Go code or Go tests, for Go style rules not enforced by a linter.
---

# Go Idiom

Always give advice in Go's idiomatic way.

## Priority & References

- **Priority:** Effective Go > Go Style Best Practices > 100 Go Mistakes > Lazy Senior Dev
- **Refs:**
  - [Effective Go](https://go.dev/doc/effective_go)
  - [Go Style Best Practices](https://google.github.io/styleguide/go/guide)
  - [100 Go Mistakes](https://100go.co/)

## Testing

- Prefer table-driven tests, unless foreseeable to have only 1-3 test cases.
- Use `package foo` (internal) by default; `package foo_test` only to break import cycles.
- Don't test trivial wrappers or getters, stdlib behaviour, call-sequence ("called once") assertions, or anything written only to raise coverage.
- `got`/`want` naming, no assertion libraries, case-literal fields in the struct's declaration order, one behaviour per test.
- Check errors with `errors.Is`/`errors.As`, never string matching.
- Never `time.Sleep` to wait on a goroutine: use a channel signal for "started" and lock acquisition for "finished".
- Expected values are literals, never computed with the code under test.
- Refs: [Go Wiki — TestComments](https://go.dev/wiki/TestComments) · 100 Go Mistakes, Testing chapter (#82–#90).

## Style

- Nil slice is the empty slice inside a program ([Code Review Comments](https://go.dev/wiki/CodeReviewComments#declaring-empty-slices)). At a serialization boundary (JSON), build a non-nil slice with `make([]T, 0, n)`. `slices.Collect` yields `nil` for an empty sequence, `slices.AppendSeq` onto a made slice does not.
- In a tight scope shorten to one register: a single letter tied to the type (`u`, `m`, `gs`) or the full word. Qualify an ID by prefixing the noun (`validUnitID`), never by abbreviating the noun to its initial.
- To settle a naming split, measure usage counts, and split them by test vs production before concluding.
- A type or const with one consumer sits directly above that function. Shared types and the file's core type cluster near the top of the file.
