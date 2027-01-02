# Verification

Conformance between the [functional model](../model/specification/README.md) and its software implementation is verified here. The generic M2 checks remain in [framework/](../framework/metamodel/README.md).

- `conformance/`: executable TypeScript CEL conformance runners and shared cases.
- `validation/`: Python Gherkin/CEL and source traceability checks.
- `test_strictdoc_traceability.py`: consumer-specific native document/source graph, backlinks and navigation regression.
- [Implementation evidence](implementation-evidence.md): previously relocated implementation annotations, pending consolidation with detailed per-capability records.
- [Framework adoption](reviews/framework-adoption.md), [framework v0.3 audit](reviews/framework-v0.3-conformance-audit.md), [ownership review](reviews/hierarchical-ownership-review.md) and [restricted-access review](reviews/restricted-access-review.md): historical review records, not new normative requirements.

Run `npm run verify` from the repository root. Native StrictDoc source relations use the existing `@relation` markers on DSL and TypeScript artifacts; the root [strictdoc_config.py](../strictdoc_config.py) selects their scope. Ordinary Markdown links are distinct. The exported view can be checked using [HTML navigation](../README.md#generate-specification-documentation). For traceability changes, run the [LSP protocol tests](../tooling/traceability-lsp/README.md#verification).

Gherkin is syntax-checked, not bound to application steps. Standalone records are separated here; existing embedded verification passages in model documents are preserved with their links and approval context until a separate reviewed semantic consolidation. A linked file or a passing test does not alone establish full coverage or product correctness.
