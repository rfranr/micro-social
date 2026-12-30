# Specification workspace

Minimal, executable specification tooling for **hierarchical capability composition**, reused from commit `fde52404b856d43381cebfdda9a23a6dc4260baf`. Other product behavior remains outside this slice; no application implementation or infrastructure is introduced.

## Artifacts

- [`capabilities.feature`](capabilities.feature): original Gherkin suspension and restoration examples.
- [`capabilities.yaml`](capabilities.yaml): original CEL postcondition for effective-set intersection and preservation of descendant local configuration.
- [`requirements.md`](requirements.md): original accepted excerpts, UIDs and links to authoritative RF-014, RN-009, RN-012 and DD-003 sources. Those sources also link back here.
- [`strictdoc_config.py`](strictdoc_config.py): native requirement-to-source range traceability; adapted project title and removed unused DIFF feature.
- [`requirements.txt`](requirements.txt): pinned direct and transitive dependencies for the tested Linux/Python environment. StrictDoc supplies most dependencies; no additional service is needed.
- [`validate.py`](validate.py): official Gherkin parsing, YAML loading, CEL compilation/evaluation (seven positive/negative cases), excerpt drift detection and trace-range checks. Nonzero exit means failure.

Exact installation, validation and documentation generation commands are in the [root README](../README.md#install-validate-and-generate-specification-documentation).

## Scope and limits

The two Gherkin scenarios describe a grandparent restriction and its reversal. They are syntax-checked, not bound to step implementations. CEL checks a proposed non-root node transition after an **ancestor-only** change; it does not compute the state. Apply the condition at every edge using the actual parent's effective set. Assume a valid finite hierarchy and a root effective set equal to its configured catalog, as in the reused experiment. Lists have set semantics. Hierarchy shape, concurrent changes and lifecycle policies are not checked.

Four UIDs × two source artifacts give eight native StrictDoc trace relationships, with forward source-range links and requirement backlinks in generated HTML. Original Markdown remains authoritative; copied excerpt drift is checked automatically. StrictDoc's Markdown support is experimental. Examples and finite evaluations are not a formal proof, an exhaustive hierarchy test, or evidence of application conformance. Gherkin↔CEL semantic alignment still requires review.

## Iterative development

Refine domain models, requirements and these specifications together. Preserve source identifiers and bidirectional traceability when changing behavior. Derive acceptance tests for sufficiently understood scope; resolve relevant ambiguities before implementation. Other open questions need not block unrelated work. Formalize additional invariants only where justified and approved, and revisit affected artifacts when functional behavior changes.
