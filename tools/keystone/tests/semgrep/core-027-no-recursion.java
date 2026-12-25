class Tree {
    // ruleid: core-027-no-recursion-java
    int depth(Node node) {
        if (node == null) { return 0; }
        return 1 + Math.max(depth(node.left), this.depth(node.right));
    }

    // ok: core-027-no-recursion-java
    int size(Node node) {
        return node.count();
    }
}
