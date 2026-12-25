# ruleid: core-027-no-recursion-python
def walk(node):
    for child in node.children:
        walk(child)
    if node.left:
        return walk(node.left) + walk(node.right)
    return 0


# ok: core-027-no-recursion-python
def flat(items):
    return [x for x in items]


class Tree:
    # ruleid: core-027-no-recursion-python
    def depth(self, node):
        return 1 + max(self.depth(c) for c in node.children)
