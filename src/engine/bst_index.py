from src.core.dynamic_array import DynamicArray
from src.core.stack import Stack


class _BSTNode:
    def __init__(self, key, record):
        self.key = key
        self.records = DynamicArray()
        self.records.append(record)
        self.left = None
        self.right = None


class PostalRangeBST:
    """BST para consultas por rango de códigos postales (ej. 97000 a 97299)."""

    def __init__(self):
        self.root = None

    @staticmethod
    def _to_int_cp(cp_str):
        digits = "".join(ch for ch in str(cp_str) if ch.isdigit())
        return int(digits) if digits else -1

    def insert(self, record):
        key = self._to_int_cp(record.cp)
        if key < 0:
            return
        if self.root is None:
            self.root = _BSTNode(key, record)
            return

        curr = self.root
        while True:
            if key == curr.key:
                curr.records.append(record)
                return
            elif key < curr.key:
                if curr.left is None:
                    curr.left = _BSTNode(key, record)
                    return
                curr = curr.left
            else:
                if curr.right is None:
                    curr.right = _BSTNode(key, record)
                    return
                curr = curr.right

    def range_query(self, low_cp, high_cp):
        low = self._to_int_cp(low_cp)
        high = self._to_int_cp(high_cp)
        result = DynamicArray()
        if self.root is None or low < 0 or high < 0 or low > high:
            return result

        stack = Stack()
        stack.push(self.root)

        while not stack.is_empty():
            node = stack.pop()
            if node is None:
                continue
            if node.key > low and node.left is not None:
                stack.push(node.left)
            if node.key < high and node.right is not None:
                stack.push(node.right)
            if low <= node.key <= high:
                for i in range(len(node.records)):
                    result.append(node.records[i])

        return result 