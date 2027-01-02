"""CLI composition: consumer project -> StrictDoc adapter -> conformance core."""

import argparse
from pathlib import Path
import sys

import yaml

from framework.adapters.strictdoc import read_model
from framework.validation import load_constraints, validate

DEFAULT_CONSTRAINTS = Path(__file__).resolve().parent / "metamodel/constraints.yaml"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--constraints", type=Path)
    args = parser.parse_args()
    path = args.constraints or DEFAULT_CONSTRAINTS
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
