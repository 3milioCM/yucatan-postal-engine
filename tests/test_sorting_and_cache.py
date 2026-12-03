import unittest
from src.core.dynamic_array import DynamicArray
from src.engine.loader import PostalRecord
from src.engine.sorting import insertion_sort, merge_sort, heap_sort, top_k_municipalities
from src.engine.lru_cache import LRUCache


class TestSortingAndCache(unittest.TestCase):
    def _sample_array(self):
        arr = DynamicArray()
        arr.append(PostalRecord("97300", "Progreso", "Colonia", "Progreso", "Yucatán"))
        arr.append(PostalRecord("97000", "Centro", "Colonia", "Mérida", "Yucatán"))
        arr.append(PostalRecord("97118", "Américas", "Fracc.", "Mérida", "Yucatán"))
        arr.append(PostalRecord("97219", "Caucel", "Fracc.", "Mérida", "Yucatán"))
        return arr

    def test_sorts_order_by_cp(self):
        key_cp = lambda r: r.cp
        for sort_fn in (insertion_sort, merge_sort, heap_sort):
            ordered = sort_fn(self._sample_array(), key_fn=key_cp)
            cps = [ordered[i].cp for i in range(len(ordered))]
            self.assertEqual(cps, sorted(cps))

    def test_top_k_municipalities_and_edge_k(self):
        arr = self._sample_array()
        top1 = top_k_municipalities(arr, k=1)
        self.assertEqual(len(top1), 1)
        self.assertEqual(top1[0][0], "Mérida")

        top_zero = top_k_municipalities(arr, k=0)
        self.assertEqual(len(top_zero), 0)

    def test_lru_cache_eviction_and_hits(self):
        cache = LRUCache(capacity=2)
        cache.put("a", 1)
        cache.put("b", 2)
        self.assertEqual(cache.get("a"), 1)  # "a" se vuelve reciente, "b" queda LRU

        cache.put("c", 3)  # desaloja "b"
        self.assertIsNone(cache.get("b"))
        self.assertEqual(cache.get("a"), 1)
        self.assertEqual(cache.get("c"), 3)


if __name__ == "__main__":
    unittest.main() 