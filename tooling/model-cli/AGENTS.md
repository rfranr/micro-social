# Implement the minimal Model CLI (iteration 1)

## Goal

Let a coding agent explore the real, typed functional model and its current metamodel without opening every document. Provide the same deterministic graph to the future visual Explorer. This is read-only tooling, not a feature of micro-social.

## Start here

- Read [tooling overview](../README.md), [M2](../../framework/metamodel/README.md), [graph/conformance core](../../framework/validation.py), [StrictDoc adapter](../../framework/adapters/strictdoc.py), and [existing validation CLI](../../framework/validate.py).
- Preserve the existing `Model`, `Relation`, and conformance behavior. Their present scope is UID-bearing document nodes and named Parent edges; File/source/test evidence is excluded.
- Reuse the pinned Python environment and StrictDoc native API. Keep StrictDoc imports inside the adapter. Use Python standard-library `argparse`, `json`, and `unittest` for the new tool; no additional dependencies.
- Put generic graph queries in a small `framework/query.py` (or equivalent core module); put CLI argument parsing/formatting under this directory. Extend the adapter/core only as needed for real metadata. Do not reparse Markdown or scrape generated HTML.
- Do not change functional artifacts, M2 grammar/constraints, behavior, LSP, or existing verification gates. If necessary information cannot be extracted from the pinned API without inventing semantics, report the limitation rather than redesigning M2.

## Required first slice

Provide a documented root-relative invocation (for example `PYTHONPATH=. .venv/bin/python tooling/model-cli/main.py --project . <command>`). Use the configured project's scope, not hardcoded micro-social paths or UID prefixes.

| Command | Behavior |
| --- | --- |
| `types` | List M2's actual declared element types, including any organizational types; distinguish functional nodes only if that distinction is available from the current model, not an invented taxonomy. |
| `schema TYPE` | Show declared fields and outgoing relation roles from the native grammar and allowed target types from the existing constraints. Do not infer missing rules or cardinalities. |
| `list [--type TYPE]` | List actual M1 nodes, with UID/type/title where available. |
| `show UID` | Return node type, title, source-relative path, authored fields (including status where present), and direct incoming/outgoing relations. |
| `neighbors UID` | Return incoming and outgoing named edges, preserving authored direction and roles. Support a direction and exact role filter. |
| `trace UID --depth N` | Bounded breadth-first traversal in both directions, with an explicit optional direction filter. Handle repeated nodes safely; return only actual edges traversed. |
| `export` | Return the whole graph in the documented format below. |
| `validate` | Reuse the existing conformance pipeline; do not implement another validator. |

All commands return JSON by default, with stable field names and deterministic sort order. Do not write to stdout except for the JSON result. Send errors to stderr; exit 0 on success, 1 on conformance failure, 2 on invalid input/configuration or unknown UID/type/role. An empty valid result succeeds. Never silently report a partial graph as a complete result.

## Shared export contract (version 1)

Document the actual contract in a README with a generated example. Top-level fields: `schema_version: 1`, `scope: "document_graph"`, `types` (declared names), `roles` (declared names), `nodes` (objects with `uid`, `type`, `title`, `path`, and `fields` mapping field names to authored values), `edges` (objects with `source`, `role`, `target`). Use null for unavailable optional metadata and document the limitation; never fabricate labels, status, line numbers or edges. Preserve separate edges with different roles between the same endpoints. Paths must be project-relative. Every edge endpoint must exist in the export. Export is generated output, not an authored or committed snapshot. File references, source ranges, tests and implementation evidence are explicitly outside this first contract.

Use authoritative grammar metadata for `schema`; expose required/optional fields and outgoing roles where supported by the pinned API, and constraints.yaml target types. Existing M2 is split between grammar and constraints: do not consolidate it into a new language in this task.

## Acceptance checks

- Core unit tests use arbitrary synthetic types and role names, independent of StrictDoc and micro-social. Cover incoming/outgoing direction, role filtering, disconnected nodes, repeated traversal paths, depth 0/1/2, cycles in an in-memory fixture, and deterministic order.
- CLI tests exercise actual subprocess exit codes, parseable JSON stdout, stderr failures for bad UIDs/types/depth, and multiple roles between endpoints.
- At least one real-project integration regression compares exported UIDs, types and directed edge tuples against the existing adapter's graph, not historical hardcoded counts. Verify a known actual requirement has correct metadata and cross-document relationships; verify schema for an actual type against current grammar and constraints. Test an incomplete yet conforming fixture.
- Run the new tests and existing `npm run verify`. Record commands, pass/fail results, metadata limitations and exact scope. Do not claim coverage of source/test edges or functional completeness.

## Non-goals

No database, daemon, MCP, RAG, indexing service, edit commands, new metamodel language, migration from StrictDoc, impact-analysis inference, or graph layout engine. No new coverage/completeness gates. Do the smallest implementation and submit a PR for review before the Explorer work.
