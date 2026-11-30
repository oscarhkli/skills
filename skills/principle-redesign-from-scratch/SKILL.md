---
name: principle-redesign-from-scratch
description: When adding a feature or asked for the best or idiomatic design, design as if the codebase were empty and the feature had existed from day one.
disable-model-invocation: true
---

# Redesign from Scratch

Existing code may be badly designed. Following its habits makes the design worse.

## Three kinds of input

| Kind | Examples | Treatment |
| --- | --- | --- |
| Hard constraints | Persisted data formats, public or deployed APIs, wire protocols, other consumers' contracts | Inputs to the design. Breaking one is called out as a migration. |
| Language and ecosystem idiom | Effective Go, JS/TS industry conventions, framework conventions | The target. Design the idiomatic way. |
| This codebase's own habits | Odd naming, a layering quirk, a pattern copied because it was already there | Ignore. |

A hard constraint keeps the old API, not its habits: new code takes its config as arguments, not a new global.

## Steps

- Read every affected file, tests included, to find the hard constraints and understand the current design. Do not read to learn what to imitate.
- Ask: "If we were doing this from scratch, what would we build?"
- Compare every materially different approach, at most five, including one that removes the problem. Show them in one table scored on pyramid layer, lines owned and language idiom. Load the language's style skill when one is installed (for example `go-idiom` for Go). Prototype only the top two before picking.
- Examine the consequences: blast radius, migration order, what gets deleted.
- Propagate the change through every reference.

## Output

Present the target design, the gap to today's code, and the smallest sequence of steps to get there. Implement the first step only if the task asked for implementation. Do not rewrite everything at once.
