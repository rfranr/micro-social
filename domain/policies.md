# Hierarchical policies

## Capability composition — accepted (DD-003)

Let C(n) denote configured capabilities and E(n) effective capabilities. At the root, E(root) is the configured root catalog. For a non-root node:

```text
E(n) = C(n) ∩ E(parent(n))
```

Thus effective capabilities always form subsets of their ancestors' effective capabilities. A descendant cannot override an ancestor's restriction.

The Suspend strategy is accepted: local selections survive an ancestor disabling a capability, but it becomes ineffective until ancestor availability returns. Restoration still requires selection at **every** intervening node. A locally unselected capability does not become effective merely because an ancestor restores it.

The following state and contracts are **derived for human review**, not new functional approvals. Sources: [RF-014](../requirements/functional.md#rf-014), [RN-009–012](../requirements/business-rules.md#rn-009), [DD-003](../decisions/003-capability-composition.md), [Gherkin](../specification/capabilities.feature) and [CEL](../specification/capabilities.yaml). Acceptance derivations and consistency findings are in the [specification workspace](../specification/README.md#capability-contract-review).

### Minimal domain state

| Element | Meaning / necessity |
|---|---|
| Nodes and parent relation | An existing finite governance hierarchy, with Platform as root and one immediate parent for each non-root node in this slice. Node identity distinguishes independent local selections. |
| `C(n)` | A set of capability identities selected at each node, including the configured root catalog. Local intent must survive suspension. |
| `E(n)` | A **derived** set computed by the equations above, not additional independent domain state. |

Capability identities are abstract; chat and map are examples, not a required catalog. Order and duplicates carry no meaning. No separate suspended flag, historical selection, restoration queue or capability instance is needed: the suspended subset is `C(n) - E(n)`. Neither `local_before` in CEL nor the before-state below is persistent domain state; each is a comparison value for a transition.

The hierarchy is an input assumption, not a hierarchy-creation contract. This slice does not settle multi-community Events or nested Events (OQ-002), catalog membership/lifecycle (RN-008 is Derived), or initialization/default selections. It does not imply that configured sets must be subsets of their parent's **current effective** set: that would contradict Suspend.

### Invariants

For every valid snapshot (RF-014, RN-009, RN-012, DD-003):

- `E(root) = C(root)`; every other `E(n) = C(n) ∩ E(parent(n))`.
- Consequently `E(n)` is a subset of `C(n)` and of every ancestor's effective set.
- Equivalently, `E(n)` is the intersection of all configured sets on the root-to-`n` path, including `n`.
- Suspension does not itself mutate any local selection. Availability returning does not override another local or ancestral omission.

Configuration preservation is a **transition** invariant for nodes not being edited, not a prohibition on intentional local edits (RN-010). An effective capability is available under capability composition only; it is not a grant of access, participation or ownership.

### Operation contracts

These are domain transformations on valid snapshots, not APIs. All contracts assume the fixed finite single-parent hierarchy above and use set semantics. They describe capability composition only: caller authority and lifecycle eligibility are external preconditions, not decided here. Invalid inputs, rejection behavior and concurrent edits are not specified. No executable application operation is introduced.

#### Inspect capability composition

- **Inputs:** a valid snapshot and an existing node `n`.
- **Preconditions:** every node on its root path has a configured set.
- **Output:** its configured and effective sets `(C(n), E(n))`; the suspended subset can be derived if needed.
- **Postconditions:** the returned effective set satisfies the invariants; no state changes.
- **Trace:** RF-014, RN-009, DD-003; CEL's intersection clauses. This supplies the observations used by SC-004/SC-005 and both Gherkin scenarios.

#### Change a local capability selection

- **Inputs:** a valid before-snapshot, an existing target node `t`, and the requested replacement set `S`. Replacement is a specification notation for the resulting local choice, not a chosen interaction design.
- **Preconditions:** the hierarchy stays fixed; the change is otherwise permitted by the domain. For a non-root node, requests that newly select a capability currently ineffective at its parent are **outside this contract pending OQ-005**. Keeping an already-selected suspended capability is not a new selection. Root catalog membership changes and selection defaults also remain outside the reviewed contract pending clarification.
- **Output:** an after-snapshot, exposing the resulting configured and effective sets. The before-snapshot is only a specification input for comparison.
- **Postconditions:** `C_after(t) = S`; for all `n != t`, `C_after(n) = C_before(n)`. Re-derive all effective sets using the after-state equations. The target and descendants therefore obey every ancestor restriction without losing their own configuration. Effective sets outside the target subtree are unchanged. The hierarchy is unchanged; effects on unmodeled runtime state are not specified here (OQ-005).
- **Suspension case:** omitting a previously selected capability from `S` makes it ineffective at `t` and every descendant, preserving every descendant's selection (SC-004).
- **Restoration case:** adding it back makes it effective at exactly those nodes whose whole root path selects it (SC-005). No separate restore operation or automatic descendant reconfiguration is needed.
- **Trace:** RF-014, RN-009–012, DD-003; both Gherkin scenarios. CEL applies to each unchanged **non-root descendant**, using its actual after-state parent effective set. Its preservation clauses must **not** be applied to the edited target when its configuration changes.

The transformation defines the outcome of an admissible edit, not a total decision procedure for accepting any request. Whether owners may initially select unavailable capabilities, and what happens to ongoing use or existing data, remain [OQ-005](../discovery/open-questions.md). Those decisions must not be inferred from these equations. Root evaluation is covered; changing the root catalog is not thereby approved.

## Ownership — accepted (DD-004)

Let O(n) be direct owners and A(n) effective authority.

```text
A(root) = O(root)
A(n) = O(n) ∪ A(parent(n))
```

Effective owners have equivalent authority over local configuration. Authority follows descendants, not ancestors or sibling nodes. A superior owner can impose a restriction on a superior node rather than relying on local precedence. Creation, ownership and reputation are separate.

Exact privileges, transfers, delegation and dispute resolution remain open.

## Visibility and access — accepted feature direction (DD-007)

Visibility and access are independent, optional policy dimensions.

Candidate visibility: Public / Restricted.
Candidate access: Open / Approval / Invitation.
Candidate default: open/public.

Candidate composition: effective visibility is the intersection of ancestor and local visibility grants; effective access is the conjunction of applicable conditions. Descendants must not bypass ancestor restrictions. This precise composition, defaults, subject sets and owner bypass behavior require confirmation; the user approved optional restricted spaces and invitation/approval support, not all these details.

No authorization implementation or policy language has been chosen.
