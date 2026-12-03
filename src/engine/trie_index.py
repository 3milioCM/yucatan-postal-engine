from src.core.dynamic_array import DynamicArray


class _TrieChildEntry:
    def __init__(self, char, node):
        self.char = char
        self.node = node


class _TrieNode:
    def __init__(self):
        self.children = DynamicArray()  # _TrieChildEntry
        self.records = DynamicArray()   # PostalRecord
        self.is_end = False


class NeighborhoodTrie:
    """Trie para autocompletar nombres de asentamientos/colonias."""

    def __init__(self):
        self.root = _TrieNode()

    @staticmethod
    def _norm(text):
        return " ".join(str(text).lower().strip().split())

    def _find_child(self, node, ch):
        for i in range(len(node.children)):
            if node.children[i].char == ch:
                return node.children[i].node
        return None

    def insert(self, record):
        word = self._norm(record.asentamiento)
        if not word:
            return
        curr = self.root
        for ch in word:
            nxt = self._find_child(curr, ch)
            if nxt is None:
                nxt = _TrieNode()
                curr.children.append(_TrieChildEntry(ch, nxt))
            curr = nxt
        curr.is_end = True
        curr.records.append(record)

    def autocomplete(self, prefix, limit=50):
        norm_prefix = self._norm(prefix)
        curr = self.root
        for ch in norm_prefix:
            curr = self._find_child(curr, ch)
            if curr is None:
                return DynamicArray()

        results = DynamicArray()
        self._collect(curr, results, limit)
        return results

    def _collect(self, node, results, limit):
        if node is None or len(results) >= limit:
            return
        if node.is_end:
            for i in range(len(node.records)):
                if len(results) >= limit:
                    return
                results.append(node.records[i])
        for i in range(len(node.children)):
            if len(results) >= limit:
                return
            self._collect(node.children[i].node, results, limit) 