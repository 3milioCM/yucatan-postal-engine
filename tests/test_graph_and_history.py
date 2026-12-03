import unittest
from src.core.dynamic_array import DynamicArray
from src.engine.loader import PostalRecord
from src.engine.graph import MunicipalityGraph
from src.engine.history import QueryHistory


class TestGraphAndHistory(unittest.TestCase):
    def test_graph_connections_bfs_and_missing_node(self):
        records = DynamicArray()
        records.append(PostalRecord("97000", "Centro", "Colonia", "Mérida", "Yucatán"))
        records.append(PostalRecord("97100", "Itzimná", "Colonia", "Kanasín", "Yucatán"))
        records.append(PostalRecord("97300", "Puerto", "Colonia", "Progreso", "Yucatán"))

        g = MunicipalityGraph()
        g.build_from_records(records)

        hops_1 = g.bfs_within_hops("Mérida (Yucatán)", 1)
        self.assertGreaterEqual(len(hops_1), 1)

        dist, path = g.shortest_path("Mérida (Yucatán)", "Kanasín (Yucatán)")
        self.assertLess(dist, float("inf"))
        self.assertGreaterEqual(len(path), 2)

        # Nodo inexistente no debe lanzar excepción
        missing_hops = g.bfs_within_hops("NoExiste (Yucatán)", 2)
        self.assertEqual(len(missing_hops), 0)

        dist_inf, empty_path = g.shortest_path("Mérida (Yucatán)", "NoExiste (Yucatán)")
        self.assertEqual(dist_inf, float("inf"))
        self.assertEqual(len(empty_path), 0)

    def test_history_queue_undo_and_redo_edges(self):
        hist = QueryHistory()
        self.assertIsNone(hist.undo())
        self.assertIsNone(hist.redo())

        hist.record("exact:97000")
        hist.record("range:97000-97299")

        self.assertEqual(hist.undo(), "range:97000-97299")
        self.assertEqual(hist.redo(), "range:97000-97299")
        self.assertIsNone(hist.redo())


if __name__ == "__main__":
    unittest.main()