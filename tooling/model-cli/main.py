"""Query or export a configured project's StrictDoc document graph."""

import argparse
from contextlib import redirect_stdout
from dataclasses import asdict
import json
from pathlib import Path
import sys

import yaml

from framework.adapters.strictdoc import NativeConformanceError, read_document_graph
from framework.query import GraphQuery
from framework.validate import DEFAULT_CONSTRAINTS
from framework.validation import load_constraints, validate


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--constraints", type=Path, default=DEFAULT_CONSTRAINTS)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("types")
    commands.add_parser("schema").add_argument("type")
    commands.add_parser("list").add_argument("--type")
    commands.add_parser("show").add_argument("uid")
    neighbors = commands.add_parser("neighbors")
    neighbors.add_argument("--role")
    trace = commands.add_parser("trace")
    trace.add_argument("--depth", type=int, required=True)
    for command in (neighbors, trace):
        command.add_argument("uid")
        command.add_argument("--direction", choices=("both", "incoming", "outgoing"),
                             default="both")
    commands.add_parser("export")
    commands.add_parser("validate")
    args = parser.parse_args()
    if args.command == "trace" and args.depth < 0:
        parser.error("--depth must be nonnegative")
    return args


def edge_objects(edges):
    return [asdict(edge) for edge in edges]


def result_for(args, graph, rules, query):
    model = graph.model

    def node(uid):
        return {"uid": uid, "type": model.nodes[uid], **graph.metadata[uid]}

    command = args.command
    if command == "types":
        return {"types": sorted(model.types)}
    if command == "schema":
        if args.type not in model.types:
            raise ValueError(f"Unknown type: {args.type}")
        definitions = graph.schemas[args.type]
        if len(definitions) != 1:
            raise ValueError(f"Conflicting grammar definitions for {args.type}")
        fields, roles = definitions[0]
        return {"type": args.type,
                "fields": [{"name": name, "required": fields[name]} for name in sorted(fields)],
                "relations": [{"role": role, "target_types": sorted(rules[role])}
                              for role in roles]}
    if command == "list":
        return {"nodes": [{key: value for key, value in node(uid).items()
                           if key in {"uid", "type", "title"}}
                          for uid in query.list_nodes(args.type)]}
    if command in {"show", "neighbors"}:
        adjacent = {name: edge_objects(edges) for name, edges in query.neighbors(
            args.uid, getattr(args, "direction", "both"), getattr(args, "role", None)
        ).items()}
        return {**node(args.uid), **adjacent} if command == "show" else {
            "uid": args.uid, **adjacent,
        }
    if command == "trace":
        distances, edges = query.trace(args.uid, args.depth, args.direction)
        return {"uid": args.uid, "nodes": [{"uid": uid, "distance": distance}
                                          for uid, distance in distances.items()],
                "edges": edge_objects(edges)}
    if command == "export":
        return {"schema_version": 1, "scope": "document_graph", "types": sorted(model.types),
                "roles": sorted(model.roles), "nodes": [node(uid) for uid in query.list_nodes()],
                "edges": edge_objects(query.edges)}
    raise AssertionError(command)


def main():
    args = parse_args()
    try:
        # The pinned native API prints progress and some errors directly.
        with redirect_stdout(sys.stderr):
            graph = read_document_graph(args.project)
        rules = load_constraints(args.constraints, graph.model)
        query = GraphQuery(graph.model)
        if args.command == "validate":
            errors = validate(graph.model, rules)
            if errors:
                for error in sorted(errors):
                    print(f"MM-TARGET: {error}", file=sys.stderr)
                return 1
            result = {"valid": True}
        else:
            result = result_for(args, graph, rules, query)
    except NativeConformanceError as exc:
        print(exc, file=sys.stderr)
        return 1
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(exc, file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
