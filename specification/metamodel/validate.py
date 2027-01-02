"""Complement native StrictDoc validation with declarative target-type rules."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from strictdoc.api import (
    Parallelizer, ProjectConfigLoader, SDocDocumentIterator, SDocNode,
    TraceabilityIndexBuilder,
)
import yaml

ROOT = Path(__file__).resolve().parents[2]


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


def read_model(root: Path) -> Model:
    """Use the pinned StrictDoc API and its project scope, not Markdown regex."""
    if not (root / "strictdoc_config.py").is_file():
        raise ValueError(f"No StrictDoc project configuration in {root}")
    with TemporaryDirectory() as output:
        config = ProjectConfigLoader.load(str(root.resolve()), output)
        config.dir_for_sdoc_cache = str(Path(output) / "cache")
        config.source_root_path = str(root.resolve())
        index = TraceabilityIndexBuilder.create(
            project_config=config, parallelizer=Parallelizer.create(False),
            skip_source_files=True,
        )
        tree = index.document_tree
        types, roles, nodes, relations = set(), set(), {}, []
        for grammar in tree.map_grammars_by_filenames.values():
            types.update(grammar.elements_by_type)
            for element in grammar.elements_by_type.values():
                for relation in element.relations:
                    if relation.relation_type == "File":
                        continue
                    if relation.relation_type != "Parent" or not relation.relation_role:
                        raise ValueError("Only named Parent document roles are supported")
                    roles.add(relation.relation_role)
        if not roles:
            raise ValueError("No named Parent roles found in project grammar")
        for document in tree.document_list:
            for node, _ in SDocDocumentIterator(document).all_content():
                if not isinstance(node, SDocNode) or not node.reserved_uid:
                    continue
                nodes[node.reserved_uid] = node.node_type
                for ref in node.relations:
                    if ref.ref_type == "File":
                        continue
                    if ref.ref_type != "Parent" or not ref.role:
                        raise ValueError("Only named Parent document references are supported")
                    relations.append(Relation(node.reserved_uid, ref.role, ref.ref_uid))
        return Model(types, roles, nodes, relations)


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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=ROOT)
    parser.add_argument("--constraints", type=Path)
    args = parser.parse_args()
    path = args.constraints or args.project / "specification/metamodel/constraints.yaml"
    try:
        model = read_model(args.project)
        rules = load_constraints(path, model)
        errors = validate(model, rules)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"Metamodel configuration error: {exc}", file=sys.stderr)
        return 2
    for error in errors:
        print(f"MM-TARGET: {error}", file=sys.stderr)
    if errors:
        print(f"Metamodel conformance FAILED ({len(errors)} errors)", file=sys.stderr)
        return 1
    print(f"Metamodel conformance PASS: {len(model.nodes)} nodes, "
          f"{len(model.relations)} document relations, {len(rules)} roles")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
