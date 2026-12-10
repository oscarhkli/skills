const names = new Map([
  ["a1", "Ada"],
  ["b2", "Bo"],
]);

export function count(ctx) {
  return names.size + ctx.extra;
}
