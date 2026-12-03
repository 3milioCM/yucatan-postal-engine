from src.core.linked_list import DoublyLinkedList


class Queue:
    """Cola FIFO respaldada por DoublyLinkedList con operaciones O(1)."""

    def __init__(self):
        self._list = DoublyLinkedList()

    def __len__(self):
        return len(self._list)

    def is_empty(self):
        return self._list.is_empty()

    def enqueue(self, value):
        self._list.append(value)

    def dequeue(self):
        if self.is_empty():
            raise IndexError("dequeue de cola vacía")
        return self._list.pop_front()

    def peek(self):
        if self.is_empty():
            raise IndexError("peek de cola vacía")
        return self._list.head.value
