# Modeling tools

These tools are interfaces to the reusable framework, not the functional model or an alternative metamodel.

| Tool | Responsibility | Status |
| --- | --- | --- |
| [Model CLI](model-cli/README.md) | Deterministic queries and export for humans and coding agents | Iteration 1 |
| [Model Explorer](model-explorer/README.md) | Visual, interactive navigation of the exported graph | Iteration 2 |
| [Traceability LSP](traceability-lsp/README.md) | Editor navigation | Existing proof of concept |

## Implementation order

1. Implement the minimal graph query/export API and CLI in one reviewable PR.
2. Build the read-only Explorer against the CLI export in a separate PR.
3. Evaluate the tools on an actual functional iteration before expanding their scope.

The current entry points are [the StrictDoc adapter](../framework/adapters/strictdoc.py), [the graph/conformance core](../framework/validation.py), and [M2](../framework/metamodel/README.md). Read them before implementing. The adapter returns a transient graph of UID-bearing document nodes and named document edges. The CLI adds parser-provided document field values and grammar metadata, not source/test evidence.

Dependencies point from tooling to framework. Keep generic query semantics in the framework; StrictDoc-specific extraction belongs solely in its adapter. The Explorer consumes the CLI's export rather than parsing the repository. Do not duplicate domain knowledge, introduce a parallel metamodel, or refactor the existing LSP in this experiment.

The [CLI iteration 1 brief](model-cli/AGENTS.md) and [Explorer iteration 2 brief](model-explorer/AGENTS.md) record their original scope.
