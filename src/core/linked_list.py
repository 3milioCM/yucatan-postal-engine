class Node:
    """Nodo para lista doblemente ligada."""

    def __init__(self, value, key=None):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class DoublyLinkedList:
    """Lista doblemente ligada con operaciones O(1) en extremos y movimiento al frente."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    def prepend(self, value, key=None):
        node = Node(value=value, key=key)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            node.next = self.head
            self.head.prev = node
            self.head = node
        self._size += 1
        return node

    def append(self, value, key=None):
        node = Node(value=value, key=key)
        if self.tail is None:
            self.head = node
            self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self._size += 1
        return node

    def remove_node(self, node):
        if node is None or self._size == 0:
            return None
        if node.prev is not None:
            node.prev.next = node.next
        else:
            self.head = node.next

        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev

        value = node.value
        node.prev = None
        node.next = None
        self._size -= 1
        return value

    def pop_front(self):
        if self.head is None:
            raise IndexError("pop_front de lista vacía")
        return self.remove_node(self.head)

    def pop_back(self):
        if self.tail is None:
            raise IndexError("pop_back de lista vacía")
        return self.remove_node(self.tail)

    def move_to_front(self, node):
        if node is None or node is self.head or self._size <= 1:
            return
        if node.prev is not None:
            node.prev.next = node.next
        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev

        node.prev = None
        node.next = self.head
        self.head.prev = node
        self.head = node

    def __iter__(self):
        current = self.head
        while current is not None:
            yield current.value
            current = current.next
