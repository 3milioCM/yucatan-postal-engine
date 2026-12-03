from src.core.dynamic_array import DynamicArray


class Heap:
    """Montículo binario respaldado por DynamicArray.

    `is_min=True` comporta como MinHeap; `is_min=False` como MaxHeap.
    Soporta claves personalizadas mediante `key_fn` (por defecto identidad).
    """

    def __init__(self, is_min=True, key_fn=None):
        self._data = DynamicArray()
        self._is_min = is_min
        self._key_fn = key_fn if key_fn is not None else (lambda x: x)

    def __len__(self):
        return len(self._data)

    def is_empty(self):
        return self._data.is_empty()

    def peek(self):
        if self.is_empty():
            raise IndexError("peek de heap vacío")
        return self._data[0]

    def _higher_priority(self, a, b):
        ka = self._key_fn(a)
        kb = self._key_fn(b)
        if self._is_min:
            return ka < kb
        return ka > kb

    def _sift_up(self, idx):
        while idx > 0:
            parent = (idx - 1) // 2
            if self._higher_priority(self._data[idx], self._data[parent]):
                self._data.swap(idx, parent)
                idx = parent
            else:
                break

    def _sift_down(self, idx):
        n = len(self._data)
        while True:
            best = idx
            left = 2 * idx + 1
            right = 2 * idx + 2
            if left < n and self._higher_priority(self._data[left], self._data[best]):
                best = left
            if right < n and self._higher_priority(self._data[right], self._data[best]):
                best = right
            if best != idx:
                self._data.swap(idx, best)
                idx = best
            else:
                break

    def push(self, value):
        self._data.append(value)
        self._sift_up(len(self._data) - 1)

    def pop(self):
        if self.is_empty():
            raise IndexError("pop de heap vacío")
        top = self._data[0]
        last = self._data.pop()
        if not self.is_empty():
            self._data[0] = last
            self._sift_down(0)
        return top

    def heapify(self, values):
        """Construye el montículo desde un iterable en O(n)."""
        self._data = DynamicArray()
        for v in values:
            self._data.append(v)
        for i in range(len(self._data) // 2 - 1, -1, -1):
            self._sift_down(i)


class MinHeap(Heap):
    def __init__(self, key_fn=None):
        super().__init__(is_min=True, key_fn=key_fn)


class MaxHeap(Heap):
    def __init__(self, key_fn=None):
        super().__init__(is_min=False, key_fn=key_fn)
