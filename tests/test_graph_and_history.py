import unittest
from src.core.dynamic_array import DynamicArray
from src.engine.loader import PostalRecord
from src.engine.graph import MunicipalityGraph
from src.engine.history import QueryHistory


class TestGraphAndHistory(unittest.TestCase):
    def test_graph_connections_bfs_and_missing_node(self):
        records = DynamicArray()
        records.append(PostalRecord("97000", "Centro", "Colonia", "Mérida", "Yucatán"))
        records.append(PostalRecord("97010", "San José Tecoh", "Colonia", "Kanasín", "Yucatán"))
        records.append(PostalRecord("97300", "Puerto", "Colonia", "Progreso", "Yucatán"))

        g = MunicipalityGraph()
        g.build_from_records(records)

        hops_1 = g.bfs_within_hops("Mérida (Yucatán)", 1)
        self.assertEqual(len(hops_1), 1)
        self.assertEqual(hops_1[0], ("Kanasín (Yucatán)", 1))

        dist, path = g.shortest_path("Mérida (Yucatán)", "Kanasín (Yucatán)")
        self.assertEqual(dist, 1.0)
        self.assertEqual(len(path), 2)

        # Nodos desconectados o inexistentes no deben lanzar excepción
        dist_unreach, empty_unreach = g.shortest_path("Mérida (Yucatán)", "Progreso (Yucatán)")
        self.assertEqual(dist_unreach, float("inf"))
        self.assertEqual(len(empty_unreach), 0)

        missing_hops = g.bfs_within_hops("NoExiste (Yucatán)", 2)
        self.assertEqual(len(missing_hops), 0)

        dist_inf, empty_path = g.shortest_path("Mérida (Yucatán)", "NoExiste (Yucatán)")
        self.assertEqual(dist_inf, float("inf"))
        self.assertEqual(len(empty_path), 0)

    def test_history_queue_undo_and_redo_edges(self):
        hist = QueryHistory()
        self.assertFalse(hist.has_pending())
        with self.assertRaises(IndexError):
            hist.next_pending()
        self.assertIsNone(hist.undo())
        self.assertIsNone(hist.redo())

        hist.enqueue_query("exact:97000")
        self.assertTrue(hist.has_pending())
        self.assertEqual(hist.next_pending(), "exact:97000")

        hist.record_executed("exact:97000")
        hist.record_executed("range:97000-97299")

        self.assertEqual(hist.undo(), "range:97000-97299")
        self.assertEqual(hist.redo(), "range:97000-97299")
        self.assertIsNone(hist.redo())


if __name__ == "__main__":
    unittest.main() 