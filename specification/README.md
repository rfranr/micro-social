# Specification workspace

Minimal, executable specification tooling for **hierarchical capability composition**, reused from commit `fde52404b856d43381cebfdda9a23a6dc4260baf`. Other product behavior remains outside this slice; no application implementation or infrastructure is introduced.

## Artifacts

- [`capabilities.feature`](capabilities.feature): original Gherkin suspension and restoration examples.
- [`capabilities.yaml`](capabilities.yaml): original CEL postcondition for effective-set intersection and preservation of descendant local configuration.
- The authoritative [functional requirements](../requirements/functional.md), [business rules](../requirements/business-rules.md) and [decision](../decisions/003-capability-composition.md) contain native Markdown UID/status metadata. There is no copied requirement baseline.
- [`strictdoc_config.py`](../strictdoc_config.py): exports those three original documents and the two DSL sources, using native requirement-to-source range traceability. Everything else is outside the export scope.
- [`requirements.txt`](requirements.txt): pinned direct and transitive dependencies for the tested Linux/Python environment. StrictDoc supplies most dependencies; no additional service is needed.
- [`validate.py`](validate.py): official Gherkin parsing, YAML loading, CEL compilation/evaluation (seven positive/negative cases), and trace-range checks. Nonzero exit means failure.

Exact installation, validation and documentation generation commands are in the [root README](../README.md#install-validate-and-generate-specification-documentation).

## Scope and limits

The two Gherkin scenarios describe a grandparent restriction and its reversal. They are syntax-checked, not bound to step implementations. CEL checks a proposed non-root node transition after an **ancestor-only** change; it does not compute the state. Apply the condition at every edge using the actual parent's effective set. Assume a valid finite hierarchy and a root effective set equal to its configured catalog, as in the reused experiment. Lists have set semantics. Hierarchy shape, concurrent changes and lifecycle policies are not checked.

Four UIDs × two source artifacts give eight native StrictDoc trace relationships, with forward source-range links and requirement backlinks in generated HTML. Each UID resolves directly to its authoritative Markdown document, with no intermediate link table or duplicate excerpts. StrictDoc's Markdown support is experimental. Examples and finite evaluations are not a formal proof, an exhaustive hierarchy test, or evidence of application conformance. The semantic review and remaining coverage gaps are recorded below.

## Capability contract review

**Status:** derived model and acceptance specifications awaiting human review; no new functional semantics approved and no application implementation. Reviewed source baseline: `276d314e4e4d37a8df4b502d5fb0c981a1e8f184` on `feature/specification-workspace`. This branch refines that baseline using Beyond Codegen Framework v0.2 (provisional). The existing Gherkin and CEL expressions are unchanged.

### Consistency and traceability

| Source | Domain interpretation / contract | Verification derivation |
|---|---|---|
| [RF-014](../requirements/functional.md#rf-014), [DD-003](../decisions/003-capability-composition.md) | [State, invariants and operations](../docs/domain/policies.md#capability-composition--accepted-dd-003): intersection along the complete ancestor path; Suspend rather than destructive cascade | Both Gherkin scenarios, CEL intersection and preservation clauses; SC-004/SC-005 below |
| [RN-009](../requirements/business-rules.md#rn-009) | Inspect and change-selection contracts bound effective sets by every ancestor | Gherkin restriction scenario; CEL first two clauses; path-bound property |
| [RN-012](../requirements/business-rules.md#rn-012) | Only the edited node's configuration changes; descendants retain local intent | Both scenarios; CEL last two clauses; suspension/restoration and frame properties |
| [RN-010](../requirements/business-rules.md#rn-010), [RN-011](../requirements/business-rules.md#rn-011) (supporting) | Local choices remain distinct; edits cannot change sibling selections | Local-omission and sibling cases below; frame property |
| [SC-004/SC-005](../requirements/scenarios.md) | Event restriction/restoration examples and the two Gherkin Community restriction/restoration examples instantiate the same change-selection contract at different depths | Test both immediate-parent and grandparent restrictions |

Findings:

- No contradiction was found between RF-014, RN-009, RN-012, DD-003, the intersection policy and the two Gherkin examples. DD-003's “cannot enable” describes **effective** availability; it does not resolve first-time **configuration** of unavailable capabilities (OQ-005).
- The first two CEL clauses enforce exactly `effective = local ∩ parent_effective`, not merely a subset. The last two enforce set equality of `local` and `local_before`. Together they describe an unchanged descendant after an ancestor edit, **not** the edit target. Names map to `C_before(n)`, `C_after(n)`, `E_after(parent(n))` and `E_after(n)` respectively.
- To assess either Gherkin example, first establish the Community's after-selection, derive its effective set from the Platform, then check Event and Social Space against their actual parents. Supplying the parent's configured set would miss a grandparent restriction. Existing finite CEL cases do not perform this hierarchy-level composition.
- Root equality and a valid finite single-parent hierarchy are explicit existing workspace assumptions, not facts checked by CEL. The root catalog formulation agrees with the current policy but catalog definition/lifecycle remains Derived (RN-008). No new catalog semantics are adopted.
- “Availability returns” is conditional on every path selection, not unconditional restoration. No stored suspended status or restoration action is implied. Capability independence in the glossary is a working vocabulary, not a resolution of OQ-005's dependency behavior.

### Derived acceptance tests

These are **test specifications**, not additional passing tests. The Gherkin parser currently checks syntax only. Preserve the existing scenarios and identifiers; no step implementations are added.

Use the existing Platform > Community > Event > Social Space hierarchy and capability identities `chat` and `map`. Unless a row says otherwise, every initial configured set is `{chat, map}` and effective sets are derived from that snapshot. For every transition also assert all unedited configured sets and the hierarchy are unchanged.

| Source / case | Action or observation | Expected result |
|---|---|---|
| SC-004; Gherkin “A grandparent restriction suspends a social-space capability” | Community removes `map` | Community, Event and Space effective sets are `{chat}`; Event and Space configured sets remain `{chat, map}`. Platform is unchanged. |
| SC-005; Gherkin “Availability returns without reconfiguring descendants” | From the previous result, Community selects `map` again | Community, Event and Space effective sets return to `{chat, map}` without descendant edits. |
| SC-004/SC-005; immediate-parent variant | Event removes `map`, then selects it again while ancestors allow it | Space suspends, then restores `map`, retaining its selection throughout; Community and Platform are unaffected. |
| RN-009; another blocker remains | Start with Community and Event selecting only `{chat}`, while Space retains `{chat, map}`; Community selects `map` again | Event and Space remain `{chat}` effective because Event still omits `map`; Space retains its suspended selection. |
| RN-009, RN-012; higher blocker remains | Start with Platform `{chat}`, other nodes `{chat, map}`; observe without editing | All non-root nodes have only `chat` effective and retain `map` locally. A locally selected parent capability is not enough. |
| RN-010, RN-012; intentional local removal | While Community blocks `map`, Space deselects its retained `map`; then Community restores `map` | Event restores `map`; Space does not. Preservation does not undo an intentional local edit. |
| RN-009, RN-012; empty sets | Community selects the empty set, then restores `{chat, map}` | Descendants first have empty effective sets, then regain both capabilities with local sets unchanged. Separately, an empty Space local set always yields an empty effective set. |
| RN-011; branch isolation | Given a sibling Space whose local set is `{chat}`, edit the first Space to `{chat}` | Sibling configuration/effectiveness and all ancestors remain unchanged. A subsequent Event restriction must be evaluated separately for both siblings. |
| RF-014, DD-003; root observation | Inspect Platform with `{chat, map}`, and separately with an empty configured catalog | Its effective set equals its configured set in each snapshot; no root catalog mutation is specified by this case. |

### General properties to test

These follow algebraically from the reviewed equations and frame conditions. They are candidates for acceptance, not formal verification results. Quantify over valid finite hierarchies and admissible edits under the [operation preconditions](../docs/domain/policies.md#operation-contracts).

- **Exactness and path bound:** each effective set equals the intersection of root-path selections, hence is contained in every path selection and ancestor effective set. Test a blocked grandparent even when the immediate parent retains the capability locally.
- **Preservation and locality:** an edit changes only its target's configured set; effective sets outside its subtree stay unchanged. Ancestor restrictions affect all relevant branches, not sibling configuration.
- **Monotonicity:** with other configured sets fixed, removing target selections cannot increase any effective set; adding admissible selections cannot decrease any effective set.
- **Conditional round trip:** changing a selection and restoring its original value, with no other changes and with both edits admissible, restores every effective set. This does not claim that runtime activity or deleted data is restored.
- **Idempotence:** replacing a selection by the same set leaves the capability snapshot unchanged; repeated inspection has no effect.
- **Set representation:** reordered or duplicate list entries in the CEL inputs do not change the constraint's result. Domain selections themselves are sets.
- **No spontaneous availability:** restoration never enables a capability omitted anywhere along the node's path. Empty configured sets and complete suspension are valid algebraic boundary cases.

The existing seven CEL evaluations cover successful suspension/restoration, ancestor-bound violation, erased configuration, missing restoration, full suspension and an extra effective capability. They do not execute the operations, cover every set/hierarchy, test siblings/root/local edits, or establish that any future implementation obeys these properties.

### Human decisions and implementation readiness

[OQ-005](../discovery/open-questions.md) directly affects this slice:

1. May a node newly select a capability ineffective at its parent? Preservation of an existing suspended selection is already accepted; acceptance/rejection of a new unavailable selection is not. The partial edit contract deliberately leaves that case undefined.
2. Does modifying the configured root catalog mean temporarily disabling an existing capability or changing catalog membership? What are the admissible identities, initialization/default selections, and effects of permanent catalog removal on retained selections? No catalog-management contract is claimed.
3. What does suspension/reactivation do to ongoing operations, existing contextual data and dependent capabilities? The model covers effective availability only, not those runtime effects.

Human review must also confirm the derived contracts, test expectations and the bounded single-parent scope (OQ-002 remains open outside that assumption). No decision on multi-parent composition is implied. Other open questions about notifications, retention, access, ownership management or proof-of-concept features do not block reviewing the pure composition model. They must be addressed only when an implementation scope includes their behavior.

**Assessment:** the fixed-hierarchy, configured/effective-set calculation and admissible selection-change outcomes are modeled sufficiently to assess a bounded implementation proposal. They are **not approved for implementation**. General capability configuration remains partial until the relevant OQ-005 choices are approved; runtime use, catalog management, hierarchy mutation, authorization, concurrency and lifecycle are outside this deliverable. No merge or implementation should occur before human review.

### Work and verification record

- Reused the existing domain policy, requirement/scenario identifiers, Gherkin and CEL; added no application design, formal language or tooling. Native StrictDoc source ranges and the LSP integration are unchanged. The new domain-contract and acceptance links are ordinary Markdown navigation, not additional exported StrictDoc relationships.
- `.venv/bin/python specification/validate.py`: **passed**, three tests including the existing seven positive/negative CEL evaluations, Gherkin parsing and trace-range checks. The new acceptance cases and general properties above remain unexecuted.
- `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`: **passed**, HTML generated under `build/specification/html` (ignored output). No claim of browser/editor verification or application conformance.
- `git diff --check`: **passed**. Source review found no semantic changes to the accepted baseline; the contracts and acceptance derivations remain subject to human approval.
- Framework feedback: a per-edge postcondition is useful but easy to mistake for the edited node's full transition contract. Explicit before/after roles and the unchanged-descendant precondition expose that gap without adding another DSL. No framework change is proposed here.

## Iterative development

Refine domain models, requirements and these specifications together. Preserve source identifiers and bidirectional traceability when changing behavior. Derive acceptance tests for sufficiently understood scope; resolve relevant ambiguities before implementation. Other open questions need not block unrelated work. Formalize additional invariants only where justified and approved, and revisit affected artifacts when functional behavior changes.
