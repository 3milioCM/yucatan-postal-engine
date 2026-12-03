import unittest
from src.core.stack import Stack
from src.core.queue import Queue


class TestStackAndQueue(unittest.TestCase):
    def test_stack_lifo(self):
        s = Stack()
        self.assertTrue(s.is_empty())
        s.push(1)
        s.push(2)
        s.push(3)
        self.assertEqual(len(s), 3)
        self.assertEqual(s.peek(), 3)
        self.assertEqual(s.pop(), 3)
        self.assertEqual(s.pop(), 2)
        self.assertEqual(s.pop(), 1)
        self.assertTrue(s.is_empty())

    def test_queue_fifo(self):
        q = Queue()
        self.assertTrue(q.is_empty())
        q.enqueue("a")
        q.enqueue("b")
        q.enqueue("c")
        self.assertEqual(len(q), 3)
        self.assertEqual(q.peek(), "a")
        self.assertEqual(q.dequeue(), "a")
        self.assertEqual(q.dequeue(), "b")
        self.assertEqual(q.dequeue(), "c")
        self.assertTrue(q.is_empty())

    def test_empty_errors(self):
        s = Stack()
        q = Queue()
        with self.assertRaises(IndexError):
            s.pop()
        with self.assertRaises(IndexError):
            s.peek()
        with self.assertRaises(IndexError):
            q.dequeue()
        with self.assertRaises(IndexError):
            q.peek()


if __name__ == "__main__":
    unittest.main()
