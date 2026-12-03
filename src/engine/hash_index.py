from src.core.dynamic_array import DynamicArray


class _HashSlot:
    def __init__(self, key, records):
        self.key = key
        self.records = records  # DynamicArray de PostalRecord


class PostalHashIndex:
    """Índice hash por código postal con resolución de colisiones por encadenamiento (buckets en DynamicArray)."""

    def __init__(self, initial_capacity=1024):
        self._capacity = max(16, initial_capacity)
        self._buckets = DynamicArray()
        for _ in range(self._capacity):
            self._buckets.append(DynamicArray())
        self._size = 0

    def _hash(self, key):
        h = 2166136261
        for ch in str(key):
            h ^= ord(ch)
            h = (h * 16777619) & 0xFFFFFFFF
        return h % self._capacity

    def _resize(self):
        old_buckets = self._buckets
        self._capacity *= 2
        self._buckets = DynamicArray()
        for _ in range(self._capacity):
            self._buckets.append(DynamicArray())
        self._size = 0

        for i in range(len(old_buckets)):
            chain = old_buckets[i]
            for j in range(len(chain)):
                slot = chain[j]
                for k in range(len(slot.records)):
                    self.insert(slot.records[k])

    def insert(self, record):
        if (self._size + 1) / self._capacity > 0.75:
            self._resize()

        key = record.cp
        idx = self._hash(key)
        chain = self._buckets[idx]

        for i in range(len(chain)):
            if chain[i].key == key:
                chain[i].records.append(record)
                return

        new_records = DynamicArray()
        new_records.append(record)
        chain.append(_HashSlot(key, new_records))
        self._size += 1

    def get(self, cp):
        """Devuelve un DynamicArray con todos los PostalRecord del CP."""
        idx = self._hash(cp)
        chain = self._buckets[idx]
        for i in range(len(chain)):
            if chain[i].key == cp:
                return chain[i].records
        return DynamicArray()