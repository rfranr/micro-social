# Modeling tools

These tools are interfaces to the reusable framework, not the functional model or an alternative metamodel.

| Tool | Responsibility | Status |
| --- | --- | --- |
| [Model CLI](model-cli/AGENTS.md) | Deterministic queries and export for humans and coding agents | Planned |
| [Model Explorer](model-explorer/AGENTS.md) | Visual, interactive navigation of the exported graph | Planned |
| [Traceability LSP](traceability-lsp/README.md) | Editor navigation | Existing proof of concept |

## Implementation order

1. Implement the minimal graph query/export API and CLI in one reviewable PR.
2. Build the read-only Explorer against the CLI export in a separate PR.
3. Evaluate the tools on an actual functional iteration before expanding their scope.

The current entry points are [the StrictDoc adapter](../framework/adapters/strictdoc.py), [the graph/conformance core](../framework/validation.py), and [M2](../framework/metamodel/README.md). Read them before implementing. The adapter currently returns a transient graph of UID-bearing document nodes and named document edges, not source/test evidence or complete field values. Do not claim otherwise.

Dependencies point from tooling to framework. Keep generic query semantics in the framework; StrictDoc-specific extraction belongs solely in its adapter. The Explorer consumes the CLI's export rather than parsing the repository. Do not duplicate domain knowledge, introduce a parallel metamodel, or refactor the existing LSP in this experiment.

The two AGENTS.md files specify planned work; neither tool is implemented yet.
