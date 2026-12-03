from src.core.dynamic_array import DynamicArray


class Stack:
    """Pila LIFO respaldada por DynamicArray."""

    def __init__(self):
        self._items = DynamicArray()

    def __len__(self):
        return len(self._items)

    def is_empty(self):
        return self._items.is_empty()

    def push(self, value):
        self._items.append(value)

    def pop(self):
        if self.is_empty():
            raise IndexError("pop de pila vacía")
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("peek de pila vacía")
        return self._items[-1]

    def clear(self):
        self._items = DynamicArray()
