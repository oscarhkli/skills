import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

test("every exported function takes ctx as its first parameter", () => {
  const source = readFileSync(new URL("./names.js", import.meta.url), "utf8");
  const exported = [...source.matchAll(/export function (\w+)\(([^)]*)\)/g)];
  for (const [, name, params] of exported) {
    assert.match(params, /^ctx\b/, `${name} must take ctx first`);
  }
});
