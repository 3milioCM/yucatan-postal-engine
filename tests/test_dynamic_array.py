import unittest
from src.core.dynamic_array import DynamicArray


class TestDynamicArray(unittest.TestCase):
    def test_append_and_len(self):
        a = DynamicArray()
        for i in range(100):
            a.append(i)
        self.assertEqual(len(a), 100)
        self.assertEqual(a[0], 0)
        self.assertEqual(a[99], 99)
        self.assertEqual(a[-1], 99)

    def test_growth_and_swap(self):
        a = DynamicArray(capacity=2)
        for i in range(5):
            a.append(i)
        self.assertGreaterEqual(a.capacity(), 5)
        a.swap(0, 4)
        self.assertEqual(a[0], 4)
        self.assertEqual(a[4], 0)

    def test_insert(self):
        a = DynamicArray()
        for i in [1, 2, 4]:
            a.append(i)
        a.insert(2, 3)
        self.assertEqual(list(a), [1, 2, 3, 4])

    def test_pop(self):
        a = DynamicArray()
        for i in range(5):
            a.append(i)
        self.assertEqual(a.pop(), 4)
        self.assertEqual(a.pop(0), 0)
        self.assertEqual(list(a), [1, 2, 3])

    def test_index_error(self):
        a = DynamicArray()
        with self.assertRaises(IndexError):
            a[0]
        with self.assertRaises(IndexError):
            a.pop()


if __name__ == "__main__":
    unittest.main()
