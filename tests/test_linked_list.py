import unittest
from src.core.linked_list import DoublyLinkedList


class TestDoublyLinkedList(unittest.TestCase):
    def test_append_prepend_and_pop(self):
        dll = DoublyLinkedList()
        dll.append("b")
        dll.prepend("a")
        dll.append("c")
        self.assertEqual(len(dll), 3)
        self.assertEqual(dll.pop_front(), "a")
        self.assertEqual(dll.pop_back(), "c")
        self.assertEqual(dll.pop_front(), "b")
        self.assertTrue(dll.is_empty())

    def test_move_to_front_and_remove_node(self):
        dll = DoublyLinkedList()
        n1 = dll.append(1)
        n2 = dll.append(2)
        n3 = dll.append(3)
        dll.move_to_front(n3)
        self.assertEqual(dll.pop_front(), 3)
        dll.remove_node(n2)
        self.assertEqual(dll.pop_front(), 1)
        self.assertIsNone(n1.next)

    def test_empty_pop_raises(self):
        dll = DoublyLinkedList()
        with self.assertRaises(IndexError):
            dll.pop_front()
        with self.assertRaises(IndexError):
            dll.pop_back()


if __name__ == "__main__":
    unittest.main()
