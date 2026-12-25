package tree

// ruleid: core-027-no-recursion-go
func walk(n *Node) int {
	if n == nil {
		return 0
	}
	return walk(n.Left) + walk(n.Right)
}

// ok: core-027-no-recursion-go
func count(items []int) int {
	return len(items)
}
