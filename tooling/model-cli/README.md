# Model CLI — iteration 1

From the repository root, use the existing pinned Python environment:

```sh
export PYTHONPATH=.
.venv/bin/python tooling/model-cli/main.py --project . types
.venv/bin/python tooling/model-cli/main.py --project . schema FUNCTIONAL_REQUIREMENT
.venv/bin/python tooling/model-cli/main.py --project . list --type FUNCTIONAL_REQUIREMENT
.venv/bin/python tooling/model-cli/main.py --project . show RF-001
.venv/bin/python tooling/model-cli/main.py --project . neighbors DD-001 --direction incoming --role 'Decision basis'
.venv/bin/python tooling/model-cli/main.py --project . trace RF-001 --depth 2
.venv/bin/python tooling/model-cli/main.py --project . export > /tmp/document-graph.json
.venv/bin/python tooling/model-cli/main.py --project . validate
```

`--project` selects a directory with a `strictdoc_config.py`; the adapter uses that configuration's document scope. Use `--constraints PATH` before the command to override the bundled constraints. Successful queries emit one JSON object. Native diagnostics and errors go to stderr. Exit codes: `0` success (including empty results), `1` model conformance failure, `2` invalid arguments, configuration, or unknown UID/type/role. Failures do not emit a graph or other JSON on stdout.

- `types` returns `types`, including organizational grammar types, without inventing functional categories.
- `schema TYPE` returns `type`, `fields` (`name`, `required`), and `relations` (`role`, `target_types`). Field and outgoing named Parent declarations come from the native grammar; target types come from the constraints. Conflicting definitions of one type are an error for `schema`, not silently merged. No cardinalities are inferred.
- `list [--type TYPE]` returns `nodes` with just `uid`, `type`, `title`. `show UID` returns one full node plus `incoming` and `outgoing` edge arrays.
- `neighbors UID` returns `uid`, `incoming`, and `outgoing`. `--direction` takes `both` (default), `incoming`, or `outgoing`. The unselected direction is empty. `--role` is an exact, case-sensitive filter.
- `trace UID --depth N [--direction ...]` returns `uid`, `nodes` (`uid`, `distance` in hops), and `edges`. Breadth-first traversal expands each reached node at most once, and only at distances less than `N`. It includes every distinct edge followed from those nodes, even if the destination had already been reached. Depth zero returns just the starting node and no edges. Edge direction always reflects authorship, not traversal direction.
- `validate` runs native graph validation and the existing complementary target-type check; success returns `{"valid": true}`. Other commands do not enforce complementary target compatibility, so the actual graph remains available for inspection when that check fails.

## Export contract (version 1)

The top-level object contains `schema_version` (`1`), `scope` (`"document_graph"`), `types` and `roles` (sorted declared names), `nodes` (sorted by UID), and `edges` (sorted by source, role, target). Each edge is a named Parent reference in authored direction, with both endpoints present. Different roles between the same endpoints remain distinct. All UID-bearing document nodes returned by the existing adapter are represented; nodes without UIDs are out of scope.

Every node has `uid`, `type`, `title`, `path`, and `fields`. `title` and `path` are `null` when unavailable. Paths are project-relative and use `/`. `fields` maps native field names to document-origin values as text, or arrays of text if repeated. Absent fields are omitted. Text reflects the pinned parser's representation (including headings mapped to `TITLE` and whitespace in statements), not a byte-for-byte source slice. No labels or status are synthesized. Document or anchor references outside the UID-bearing node graph cannot be exported as edges; the CLI fails instead of dropping those edges. File references, source ranges, tests, and implementation evidence are outside this contract. Neither this graph nor a successful validation establishes functional completeness or readiness.

Generated excerpt from the repository's `export` above (only `nodes` and `edges`, filtered to one edge and its endpoints). Generate the full export on demand; no graph snapshot is tracked.

```json
{
  "nodes": [
    {
      "fields": {
        "STATEMENT": "Persistent individual identity.\n\n",
        "TITLE": "User",
        "UID": "DC-USER"
      },
      "path": "model/domain/glossary.md",
      "title": "User",
      "type": "ACTOR",
      "uid": "DC-USER"
    },
    {
      "fields": {
        "STATEMENT": "Many to many via Event Interest\n\n",
        "STATUS": "Accepted",
        "TITLE": "User ↔ Event",
        "UID": "DR-USER-EVENT"
      },
      "path": "model/domain/relationships.md",
      "title": "User ↔ Event",
      "type": "DOMAIN_RELATION",
      "uid": "DR-USER-EVENT"
    }
  ],
  "edges": [
    {
      "role": "Endpoint",
      "source": "DR-USER-EVENT",
      "target": "DC-USER"
    }
  ]
}
```

## Acceptance checks

Run from the root with the pinned environment:

| Command | Iteration 1 result |
| --- | --- |
| `PYTHONPATH=. .venv/bin/python -m unittest discover -s framework/tests -p test_query.py` | Pass: 4 core tests |
| `PYTHONPATH=. .venv/bin/python -m unittest discover -s tooling/model-cli` | Pass: 4 CLI tests, including the real-project adapter comparison and an incomplete conforming fixture |
| `npm run verify` | Pass: existing conformance, model, behavior, specification, typecheck, and traceability checks; no gate changed |
