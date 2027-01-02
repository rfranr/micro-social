"""Deterministic, read-only queries over the framework document graph."""

from collections import deque

from framework.validation import Model, Relation


def edge_key(edge: Relation) -> tuple[str, str, str]:
    return edge.source, edge.role, edge.target


class GraphQuery:
    def __init__(self, model: Model):
        self.model = model
        self.edges = sorted(model.relations, key=edge_key)
        self._incoming: dict[str, list[Relation]] = {uid: [] for uid in model.nodes}
        self._outgoing: dict[str, list[Relation]] = {uid: [] for uid in model.nodes}
        for edge in self.edges:
            if edge.source not in model.nodes or edge.target not in model.nodes:
                raise ValueError(f"Edge endpoint outside the document graph: {edge_key(edge)}")
            self._outgoing[edge.source].append(edge)
            self._incoming[edge.target].append(edge)

    def list_nodes(self, node_type: str | None = None) -> list[str]:
        if node_type is not None and node_type not in self.model.types:
            raise ValueError(f"Unknown type: {node_type}")
        return sorted(uid for uid, kind in self.model.nodes.items()
                      if node_type is None or kind == node_type)

    def neighbors(self, uid: str, direction: str = "both", role: str | None = None
                  ) -> dict[str, list[Relation]]:
        if uid not in self.model.nodes:
            raise ValueError(f"Unknown UID: {uid}")
        if direction not in {"both", "incoming", "outgoing"}:
            raise ValueError(f"Unknown direction: {direction}")
        if role is not None and role not in self.model.roles:
            raise ValueError(f"Unknown role: {role}")
        return {
            name: [edge for edge in index[uid] if role is None or edge.role == role]
            if direction in {name, "both"} else []
            for name, index in (("incoming", self._incoming), ("outgoing", self._outgoing))
        }

    def trace(self, uid: str, depth: int, direction: str = "both"
              ) -> tuple[dict[str, int], list[Relation]]:
        if depth < 0:
            raise ValueError("Depth must be nonnegative")
        self.neighbors(uid, direction)  # Validate even at depth zero.
        distances = {uid: 0}
        queue = deque([uid])
        edges = set()
        while queue:
            current = queue.popleft()
            distance = distances[current]
            if distance == depth:
                continue
            adjacent = self.neighbors(current, direction)
            for name in ("incoming", "outgoing"):
                for edge in adjacent[name]:
                    endpoint = edge.source if name == "incoming" else edge.target
                    edges.add(edge)
                    if endpoint not in distances:
                        distances[endpoint] = distance + 1
                        queue.append(endpoint)
        return dict(sorted(distances.items())), sorted(edges, key=edge_key)
