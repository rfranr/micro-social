"""Model-conformance core: graph values and declarative constraints, no StrictDoc."""

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Relation:
    source: str
    role: str
    target: str


@dataclass
class Model:
    types: set[str]
    roles: set[str]
    nodes: dict[str, str]
    relations: list[Relation]


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject duplicate YAML keys instead of silently overriding rules."""

    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise ValueError("Constraint keys must be strings")
            if key in seen:
                raise ValueError(f"Duplicate constraint key: {key}")
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


def load_constraints(path: Path, model: Model) -> dict[str, frozenset[str]]:
    """Fail closed on misspelled, missing or malformed declarations."""
    data = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    if not isinstance(data, dict) or set(data) != {"relation_targets"}:
        raise ValueError("Expected exactly one top-level key: relation_targets")
    rules = data["relation_targets"]
    if not isinstance(rules, dict):
        raise ValueError("relation_targets must be a mapping")
    missing, unknown = model.roles - rules.keys(), rules.keys() - model.roles
    if missing or unknown:
        raise ValueError(f"Role mismatch: missing={sorted(missing)}, unknown={sorted(unknown)}")
    result = {}
    for role, targets in rules.items():
        if (not isinstance(targets, list) or not targets
                or any(not isinstance(t, str) or t not in model.types for t in targets)
                or len(targets) != len(set(targets))):
            raise ValueError(f"{role}: expected a nonempty list of distinct grammar types")
        result[role] = frozenset(targets)
    return result


def validate(model: Model, rules: dict[str, frozenset[str]]) -> list[str]:
    """Interpret the declarations without knowing any functional artifact types."""
    errors = []
    for edge in model.relations:
        actual = model.nodes[edge.target]
        expected = rules[edge.role]
        if actual not in expected:
            errors.append(
                f"{edge.source} -> {edge.role} -> {edge.target}: "
                f"expected {' | '.join(sorted(expected))}, found {actual}"
            )
    return errors
