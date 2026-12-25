// ruleid: core-027-no-recursion-rust
fn walk(n: &Node) -> u32 {
    walk(&n.left) + walk(&n.right)
}

// ok: core-027-no-recursion-rust
fn count(items: &[u32]) -> usize {
    items.len()
}
