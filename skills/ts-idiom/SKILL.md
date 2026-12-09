---
name: ts-idiom
description: Use when writing, reviewing or explaining TypeScript or React code or tests, for style rules agents tend to miss and for explaining TypeScript to a Go or Java developer.
---

# TypeScript Idiom

## Readability

- Readable for a reader who knows Go or Java but not TypeScript beats short code. When idiomatic and readable conflict, name the tradeoff in one line.
- Chained `.map`, `.filter` and `.flatMap` are fine. Avoid the `[]`-as-skip `flatMap` trick.
- Use `?`, `?.`, `??` and ternaries only when simple: the whole right-hand side of a named const. Never inside an object literal, a call, a callback or a longer condition. Never nest ternaries.
- Write no code comments. Lint bans them; explanations live in chat or the PR.

## Types

- No `as` (use `satisfies` or a typed construction; `as const` is fine), no `any`, no `!`.
- Where a lint rule can enforce a rule, add the rule instead of prose.

## Layout

- In a file, the public entry function comes first, then private helpers in call order.
- Name a helper by what it does.

## Tests

- Table-driven with `it.each`, at the lowest pyramid layer.
- Skip an exhaustive sweep of combinations that a rule table covers.
- A data table gets one hand-typed row per entry.

## Explaining to the human

- Map each construct to a Go or Java one, in plain English.
- Say the entry point and reading order first.
- Explain a construct once. Never re-teach what the human already said they know.
- Do not teach `?` or `??`.
