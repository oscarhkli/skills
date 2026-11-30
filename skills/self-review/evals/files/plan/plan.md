# Plan: add a --json flag to the report command

## Goal

`report --json` prints the report as a JSON object. Without the flag the output is unchanged.

## Steps

- In `cmd/report.go`, add a boolean `--json` flag next to the existing flags.
- When the flag is set, marshal the `Report` struct with `encoding/json` and print it.
- Leave the text path untouched.

## Verification

- Unit test in `cmd/report_test.go`: with `--json`, the output parses as JSON and has the `total` field.
- Unit test: without the flag, the output equals the current text output.
