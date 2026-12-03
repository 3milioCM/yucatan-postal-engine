import unittest
from src.core.dynamic_array import DynamicArray
from src.engine.loader import PostalRecord
from src.engine.hash_index import PostalHashIndex
from src.engine.bst_index import PostalRangeBST
from src.engine.trie_index import NeighborhoodTrie


class TestIndexes(unittest.TestCase):
    def setUp(self):
        self.records = DynamicArray()
        self.records.append(PostalRecord("97000", "Centro", "Colonia", "Mérida", "Yucatán"))
        self.records.append(PostalRecord("97118", "Fracc. Las Américas", "Fraccionamiento", "Mérida", "Yucatán"))
        self.records.append(PostalRecord("97219", "Ciudad Caucel", "Fraccionamiento", "Mérida", "Yucatán"))
        self.records.append(PostalRecord("97300", "Progreso Centro", "Colonia", "Progreso", "Yucatán"))

    def test_hash_index_exact_and_missing(self):
        idx = PostalHashIndex()
        for i in range(len(self.records)):
            idx.insert(self.records[i])

        found = idx.get("97000")
        self.assertGreaterEqual(len(found), 1)
        self.assertEqual(found[0].asentamiento, "Centro")

        missing = idx.get("00000")
        self.assertEqual(len(missing), 0)

    def test_bst_range_query_and_edge_cases(self):
        bst = PostalRangeBST()
        for i in range(len(self.records)):
            bst.insert(self.records[i])

        in_range = bst.range_query(97000, 97250)
        self.assertEqual(len(in_range), 3)

        # Rango invertido o vacío debe devolver arreglo vacío sin fallar
        empty_range = bst.range_query(97500, 97000)
        self.assertEqual(len(empty_range), 0)

    def test_trie_prefix_search(self):
        trie = NeighborhoodTrie()
        for i in range(len(self.records)):
            trie.insert(self.records[i])

        matches = trie.autocomplete("ciudad")
        self.assertGreaterEqual(len(matches), 1)

        limited = trie.autocomplete("ciudad", limit=1)
        self.assertLessEqual(len(limited), 1)

        no_matches = trie.autocomplete("inexistente_xyz")
        self.assertEqual(len(no_matches), 0)


if __name__ == "__main__":
    unittest.main() 