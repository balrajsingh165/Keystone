// ruleid: core-027-no-recursion-ts
function walk(node: Node): number {
  if (!node) { return 0; }
  return walk(node.left) + walk(node.right);
}

// ok: core-027-no-recursion-ts
function count(items: number[]): number {
  return items.length;
}
