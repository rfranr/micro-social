import unittest

from framework.query import GraphQuery
from framework.validation import Model, Relation


class QueryTests(unittest.TestCase):
    def setUp(self):
        self.ab = Relation("a", "feeds", "b")
        self.parallel = Relation("a", "labels", "b")
        self.ac = Relation("a", "feeds", "c")
        self.bd = Relation("b", "feeds", "d")
        self.cd = Relation("c", "feeds", "d")
        self.da = Relation("d", "feeds", "a")
        self.bc = Relation("b", "labels", "c")
        self.edges = [self.da, self.cd, self.parallel, self.bc, self.bd, self.ac, self.ab]
        self.model = Model({"Box", "Point"}, {"feeds", "labels"},
                           dict.fromkeys("zdcba", "Box"), self.edges)
        self.query = GraphQuery(self.model)

    def test_neighbors_direction_and_role(self):
        self.assertEqual(self.query.neighbors("a"), {
            "incoming": [self.da], "outgoing": [self.ab, self.ac, self.parallel],
        })
        self.assertEqual(self.query.neighbors("a", "incoming"), {
            "incoming": [self.da], "outgoing": [],
        })
        self.assertEqual(self.query.neighbors("a", "outgoing", "labels"), {
            "incoming": [], "outgoing": [self.parallel],
        })
        self.assertEqual(self.query.neighbors("z"), {"incoming": [], "outgoing": []})

    def test_trace_depth_cycles_and_repeated_paths(self):
        trace = self.query.trace
        self.assertEqual(trace("a", 0), ({"a": 0}, []))
        self.assertEqual(trace("a", 1, "outgoing"), (
            {"a": 0, "b": 1, "c": 1}, [self.ab, self.ac, self.parallel],
        ))
        self.assertEqual(trace("a", 2, "outgoing"), (
            {"a": 0, "b": 1, "c": 1, "d": 2},
            [self.ab, self.ac, self.parallel, self.bd, self.bc, self.cd],
        ))
        self.assertEqual(trace("a", 1, "incoming"), ({"a": 0, "d": 1}, [self.da]))
        self.assertEqual(trace("a", 1)[1], [self.ab, self.ac, self.parallel, self.da])
        self.assertEqual(trace("a", 30, "outgoing")[0], {"a": 0, "b": 1, "c": 1, "d": 2})
        self.assertEqual(trace("a", 30, "outgoing")[1][-1], self.da)
        self.assertEqual(trace("z", 2), ({"z": 0}, []))

    def test_order_is_independent_of_input_order(self):
        self.assertEqual(self.query.list_nodes(), ["a", "b", "c", "d", "z"])
        self.assertEqual(self.query.list_nodes("Point"), [])
        self.model.relations = list(reversed(self.edges))
        reordered = GraphQuery(self.model)
        self.assertEqual(reordered.edges, self.query.edges)
        self.assertEqual(reordered.trace("a", 2), self.query.trace("a", 2))

    def test_missing_edge_endpoint_is_not_silently_discarded(self):
        self.model.relations.append(Relation("a", "feeds", "absent"))
        with self.assertRaisesRegex(ValueError, "outside the document graph"):
            GraphQuery(self.model)
