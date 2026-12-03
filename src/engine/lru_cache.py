from src.core.dynamic_array import DynamicArray


class _DLLNode:
    """Nodo de lista doblemente enlazada para el orden de uso reciente."""

    def __init__(self, key=None, value=None):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class _CacheHashSlot:
    """Entrada en cubeta de la tabla hash del LRU Cache."""

    def __init__(self, key, node):
        self.key = key
        self.node = node


class PostalLRUCache:
    """
    LRU Cache construido desde cero con:
      - Lista doblemente enlazada propia (_DLLNode) para orden O(1).
      - Tabla hash propia sobre DynamicArray para búsqueda O(1).
    """

    def __init__(self, capacity=128):
        self.capacity = max(1, capacity)
        self._table_cap = max(16, self.capacity * 2)
        self._buckets = DynamicArray()
        for _ in range(self._table_cap):
            self._buckets.append(DynamicArray())

        self._size = 0
        self.hits = 0
        self.misses = 0

        # Nodos centinela: head.next = más reciente, tail.prev = menos reciente
        self.head = _DLLNode()
        self.tail = _DLLNode()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _hash(self, key):
        h = 2166136261
        for ch in str(key):
            h ^= ord(ch)
            h = (h * 16777619) & 0xFFFFFFFF
        return h % self._table_cap

    def _table_get(self, key):
        idx = self._hash(key)
        chain = self._buckets[idx]
        for i in range(len(chain)):
            if chain[i].key == key:
                return chain[i].node
        return None

    def _table_put(self, key, node):
        idx = self._hash(key)
        chain = self._buckets[idx]
        for i in range(len(chain)):
            if chain[i].key == key:
                chain[i].node = node
                return
        chain.append(_CacheHashSlot(key, node))

    def _table_remove(self, key):
        idx = self._hash(key)
        chain = self._buckets[idx]
        n = len(chain)
        for i in range(n):
            if chain[i].key == key:
                # Reemplazar por el último elemento y hacer pop para O(1)
                if i != n - 1:
                    chain[i] = chain[n - 1]
                chain.pop()
                return

    def _remove_node(self, node):
        prev_n = node.prev
        next_n = node.next
        prev_n.next = next_n
        next_n.prev = prev_n

    def _add_to_front(self, node):
        node.prev = self.head
        node.next = self.head.next
        self.head.next.prev = node
        self.head.next = node

    def _move_to_front(self, node):
        self._remove_node(node)
        self._add_to_front(node)

    def get(self, key):
        node = self._table_get(key)
        if node is None:
            self.misses += 1
            return None
        self.hits += 1
        self._move_to_front(node)
        return node.value

    def put(self, key, value):
        node = self._table_get(key)
        if node is not None:
            node.value = value
            self._move_to_front(node)
            return

        if self._size >= self.capacity:
            lru = self.tail.prev
            if lru is not self.head:
                self._remove_node(lru)
                self._table_remove(lru.key)
                self._size -= 1

        new_node = _DLLNode(key, value)
        self._add_to_front(new_node)
        self._table_put(key, new_node)
        self._size += 1

    def hit_rate(self):
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return (self.hits / total) * 100.0