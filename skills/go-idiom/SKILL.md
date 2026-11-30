---
name: go-idiom
description: Use when writing, reviewing or refactoring Go code or Go tests, for Go style rules agents tend to miss.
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

- Don't test trivial wrappers or getters (including a fresh value's default state, such as a "starts inactive" check), stdlib behaviour, call-sequence ("called once") assertions, or anything written only to raise coverage.
- One behaviour per test.

## Style

- Nil slice is the empty slice inside a program ([Code Review Comments](https://go.dev/wiki/CodeReviewComments#declaring-empty-slices)). At a serialization boundary (JSON), build a non-nil slice with `make([]T, 0, n)`.
- Qualify an ID by prefixing the noun (`validUnitID`), never by abbreviating the noun to its initial.
- To settle a naming split, measure usage counts, and split them by test vs production before concluding.
- A type or const with one consumer sits directly above that function. Shared types and the file's core type cluster near the top of the file.
