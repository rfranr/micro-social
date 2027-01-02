# Capabilities

**Grammar**: @traceability

## Capability contract review

**Type**: SECTION

**Status:** the bounded TypeScript domain model is provisionally approved by the human request for this iteration; the two operations are implemented and verified as recorded below. OQ-005 remains open and no additional functional semantics are adopted. Initial source review baseline: `276d314e4e4d37a8df4b502d5fb0c981a1e8f184` on `feature/specification-workspace`; implementation starts from `bd8f035`, with tests committed first as `396dbe3`. This branch follows Beyond Codegen Framework v0.2 (provisional). The existing Gherkin and CEL expressions are unchanged.

### Consistency and traceability

**Type**: SECTION

| Source | Domain interpretation / contract | Verification derivation |
|---|---|---|
| [RF-014](../requirements/functional.md#rf-014), [DD-003](../decisions/003-capability-composition.md) | [State, invariants and operations](capabilities.md#capability-composition-accepted-dd-003): intersection along the complete ancestor path; Suspend rather than destructive cascade | Both Gherkin scenarios, CEL intersection and preservation clauses; SC-004/SC-005 below |
| [RN-009](../requirements/business-rules.md#rn-009) | Inspect and change-selection contracts bound effective sets by every ancestor | Gherkin restriction scenario; CEL first two clauses; path-bound property |
| [RN-012](../requirements/business-rules.md#rn-012) | Only the edited node's configuration changes; descendants retain local intent | Both scenarios; CEL last two clauses; suspension/restoration and frame properties |
| [RN-010](../requirements/business-rules.md#rn-010), [RN-011](../requirements/business-rules.md#rn-011) (supporting) | Local choices remain distinct; edits cannot change sibling selections | Local-omission and sibling cases below; frame property |
| [SC-004/SC-005](../requirements/scenarios.md) | Event restriction/restoration examples and the two Gherkin Community restriction/restoration examples instantiate the same change-selection contract at different depths | Test both immediate-parent and grandparent restrictions |

Findings:

- No contradiction was found between RF-014, RN-009, RN-012, DD-003, the intersection policy and the two Gherkin examples. DD-003's “cannot enable” describes **effective** availability; it does not resolve first-time **configuration** of unavailable capabilities (OQ-005).
- The first two CEL clauses enforce exactly `effective = local ∩ parent_effective`, not merely a subset. The last two enforce set equality of `local` and `local_before`. Together they describe an unchanged descendant after an ancestor edit, **not** the edit target. Names map to `C_before(n)`, `C_after(n)`, `E_after(parent(n))` and `E_after(n)` respectively.
- To assess either Gherkin example, first establish the Community's after-selection, derive its effective set from the Platform, then check Event and Social Space against their actual parents. Supplying the parent's configured set would miss a grandparent restriction. The original seven finite CEL cases do not perform this hierarchy-level composition; the implementation-results check now does.
- Root equality and a valid finite single-parent hierarchy are explicit existing workspace assumptions, not facts checked by CEL. The root catalog formulation agrees with the current policy but catalog definition/lifecycle remains Derived (RN-008). No new catalog semantics are adopted.
- “Availability returns” is conditional on every path selection, not unconditional restoration. No stored suspended status or restoration action is implied. Capability independence in the glossary is a working vocabulary, not a resolution of OQ-005's dependency behavior.

### Derived acceptance tests

**Type**: SECTION

These acceptance derivations now have executable cases in [`capabilities.test.ts`](../../implementation/domain/capabilities.test.ts). Both Gherkin scenario names are retained as Node test names. The Gherkin parser still checks syntax only; no application step implementations or test generator are added.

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

**Type**: SECTION

These follow algebraically from the reviewed equations and frame conditions. Executable tests check finite instances, not formal verification or exhaustive results over all hierarchies. They apply to valid finite hierarchies and admissible edits under the [operation preconditions](capabilities.md#operation-contracts).

- **Exactness and path bound:** each effective set equals the intersection of root-path selections, hence is contained in every path selection and ancestor effective set. Test a blocked grandparent even when the immediate parent retains the capability locally.
- **Preservation and locality:** an edit changes only its target's configured set; effective sets outside its subtree stay unchanged. Ancestor restrictions affect all relevant branches, not sibling configuration.
- **Monotonicity:** with other configured sets fixed, removing target selections cannot increase any effective set; adding admissible selections cannot decrease any effective set.
- **Conditional round trip:** changing a selection and restoring its original value, with no other changes and with both edits admissible, restores every effective set. This does not claim that runtime activity or deleted data is restored.
- **Idempotence:** replacing a selection by the same set leaves the capability snapshot unchanged; repeated inspection has no effect.
- **Set representation:** reordered or duplicate list entries in the CEL inputs do not change the constraint's result. Domain selections themselves are sets.
- **No spontaneous availability:** restoration never enables a capability omitted anywhere along the node's path. Empty configured sets and complete suspension are valid algebraic boundary cases.

The original seven CEL evaluations still cover successful suspension/restoration, ancestor-bound violation, erased configuration, missing restoration, full suspension and an extra effective capability. Separately, the Node tests now execute the operations, including sibling/root observations and local edits. No finite suite covers every set/hierarchy or proves these properties universally.

### Human decisions and implementation readiness

**Type**: SECTION

[OQ-005](../discovery/open-questions.md) directly affects this slice:

1. May a node newly select a capability ineffective at its parent? Preservation of an existing suspended selection is already accepted; acceptance/rejection of a new unavailable selection is not. The partial edit contract deliberately leaves that case undefined.
2. Does modifying the configured root catalog mean temporarily disabling an existing capability or changing catalog membership? What are the admissible identities, initialization/default selections, and effects of permanent catalog removal on retained selections? No catalog-management contract is claimed.
3. What does suspension/reactivation do to ongoing operations, existing contextual data and dependent capabilities? The model covers effective availability only, not those runtime effects.

The current human request provisionally approves the bounded TypeScript model for this implementation iteration (OQ-002 remains open outside its single-parent assumption). Further functional decisions still require human approval. No decision on multi-parent composition is implied. Other open questions about notifications, retention, access, ownership management or proof-of-concept features do not block reviewing the pure composition model. They must be addressed only when an implementation scope includes their behavior.

**Assessment:** the fixed-hierarchy configured/effective-set calculation and admissible selection-change outcomes are now implemented within the provisionally approved scope. General capability configuration remains partial until the relevant OQ-005 choices are approved; runtime use, catalog management, hierarchy mutation, authorization, concurrency and lifecycle remain outside this deliverable. Inputs are required to satisfy the existing preconditions; behavior outside them is not specified or tested. No merge or broader implementation is approved.

### Work and verification record

**Type**: SECTION

- Reused the existing domain policy, identifiers, Gherkin and CEL. No dependency, framework, generator or new tooling was added; the existing validator was extended. LSP scope already includes the TypeScript tests. StrictDoc source ranges/integration remain unchanged.
- Tests-first commit `396dbe3`: Node tests and the implementation-results CEL check failed because declaration-only functions had no runtime exports. The implementation and evidence metadata follow in a separate commit. No functional `Status` values were changed.
- `node --test implementation/domain/capabilities.test.ts`: **passed**, 11 tests on Node.js 24.16.0. Includes the two Gherkin examples, immediate-parent restriction/restoration, other blockers, intentional local removal, empty sets, siblings, root observation, set semantics, 256 two-capability hierarchy snapshots, and 256 admissible Community-edit cases checking frames, monotonicity, idempotence and conditional round trips. Tests execute natively with Node's TypeScript support.
- `npx --yes --package typescript@5.9.3 tsc --project implementation/domain/tsconfig.json`: **passed** for the domain implementation. Node tests are executed, not included in this compiler project; no Node type-package dependency was introduced.
- `.venv/bin/python verification/validate.py`: **passed**, four tests. The new check invokes the actual TypeScript functions in Node, collects 708 unchanged-descendant observations from 452 admissible Community/Event transitions across 64 configured hierarchies, then evaluates each with the unchanged `capabilities.yaml` CEL expression using the existing CEL interpreter. `parent_effective` comes from inspection of the actual after-state parent. The root is fixed to `{chat, map}` in this matrix; newly unavailable selections are excluded by the existing precondition. These are actual results, not manually supplied effective-set fixtures. The seven original positive/negative CEL cases and Gherkin/trace checks also pass.
- `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`: **passed**, 10 protocol tests, now also scanning the new TypeScript test annotations and checking bidirectional requirement navigation.
- `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`: **passed**, HTML generated under `build/specification/html` (ignored output). No browser/editor UI verification or whole-application conformance is claimed.
- `git diff --check`: **passed**. `Implementation` notes record scoped completion and link to this evidence separately from unchanged functional approval statuses. They are requirement-body metadata, not new StrictDoc grammar fields: the initial native-field representation failed export and was corrected without changing the grammar/integration. They do not establish a new framework lifecycle vocabulary or claim that open questions are resolved.
- Framework feedback: a per-edge postcondition is useful but easy to mistake for the edited node's full transition contract. Explicit before/after roles and the unchanged-descendant precondition expose that gap without adding another DSL. No framework change is proposed here.

## Capability composition — accepted (DD-003)

**Type**: SECTION

Let C(n) denote configured capabilities and E(n) effective capabilities. At the root, E(root) is the configured root catalog. For a non-root node:

```text
E(n) = C(n) ∩ E(parent(n))
```

Thus effective capabilities always form subsets of their ancestors' effective capabilities. A descendant cannot override an ancestor's restriction.

The Suspend strategy is accepted: local selections survive an ancestor disabling a capability, but it becomes ineffective until ancestor availability returns. Restoration still requires selection at **every** intervening node. A locally unselected capability does not become effective merely because an ancestor restores it.

The following state and contracts are derived; the corresponding bounded TypeScript model is **provisionally approved** for implementation. This does not approve any additional functional semantics. Sources: [RF-014](../requirements/functional.md#rf-014), [RN-009–012](../requirements/business-rules.md#rn-009), [DD-003](../decisions/003-capability-composition.md), [Gherkin](capabilities.feature) and [CEL](capabilities.yaml). Acceptance derivations and consistency findings are in the [specification workspace](capabilities.md#capability-contract-review).

### Minimal domain state

**Type**: SECTION

[TypeScript domain model](../../implementation/domain/capabilities.ts).

Capability identities are abstract; chat and map are examples, not a required catalog. Order and duplicates carry no meaning. No separate suspended flag, historical selection, restoration queue or capability instance is needed: the suspended subset is `C(n) - E(n)`. Neither `local_before` in CEL nor the before-state below is persistent domain state; each is a comparison value for a transition.

The hierarchy is an input assumption, not a hierarchy-creation contract. This slice does not settle multi-community Events or nested Events (OQ-002), catalog membership/lifecycle (RN-008 is Derived), or initialization/default selections. It does not imply that configured sets must be subsets of their parent's **current effective** set: that would contradict Suspend.

### Invariants

**Type**: SECTION

For every valid snapshot (RF-014, RN-009, RN-012, DD-003):

- `E(root) = C(root)`; every other `E(n) = C(n) ∩ E(parent(n))`.
- Consequently `E(n)` is a subset of `C(n)` and of every ancestor's effective set.
- Equivalently, `E(n)` is the intersection of all configured sets on the root-to-`n` path, including `n`.
- Suspension does not itself mutate any local selection. Availability returning does not override another local or ancestral omission.

Configuration preservation is a **transition** invariant for nodes not being edited, not a prohibition on intentional local edits (RN-010). An effective capability is available under capability composition only; it is not a grant of access, participation or ownership.

### Operation contracts

**Type**: SECTION

These are domain transformations on valid snapshots, not APIs. All contracts assume the fixed finite single-parent hierarchy above and use set semantics. They describe capability composition only: caller authority and lifecycle eligibility are external preconditions, not decided here. Both operations enforce target existence: a nonexistent target node throws a plain `Error`, preserving the entire input state. Empty/opaque node identities are valid when present. Hierarchy validity (finite, acyclic, one root, existing parents/configured sets), authority/lifecycle eligibility and otherwise admissible edits remain caller obligations with no implemented/verified production guarantor. No full-hierarchy validation or additional rejection policy is approved; other invalid-input and concurrency outcomes remain unspecified. The two bounded operations are implemented in the linked TypeScript model; no broader application behavior is introduced.

#### Inspect capability composition

**Type**: CONTRACT \
**UID**: CAP-INSPECT
**Relations**:
- **Type**: `Parent` \
  **ID**: `RF-014` \
  **Role**: `Contract basis`
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `RN-009` \
  **Role**: `Governing rule`

- **Inputs:** an otherwise valid snapshot and node `n`; nonexistent target rejection is enforced.
- **Preconditions:** every node on its root path has a configured set.
- **Output:** its configured and effective sets `(C(n), E(n))`; the suspended subset can be derived if needed.
- **Postconditions:** the returned effective set satisfies the invariants; no state changes.
- **Verification:** CEL's intersection clauses. This supplies the observations used by SC-004/SC-005 and both Gherkin scenarios.

#### Change a local capability selection

**Type**: CONTRACT \
**UID**: CAP-CHANGE
**Relations**:
- **Type**: `Parent` \
  **ID**: `RF-014` \
  **Role**: `Contract basis`
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `RN-009` \
  **Role**: `Governing rule`
- **Type**: `Parent` \
  **ID**: `RN-010` \
  **Role**: `Governing rule`
- **Type**: `Parent` \
  **ID**: `RN-011` \
  **Role**: `Governing rule`
- **Type**: `Parent` \
  **ID**: `RN-012` \
  **Role**: `Governing rule`

- **Inputs:** an otherwise valid before-snapshot, target node `t` (nonexistent target rejection is enforced), and the requested replacement set `S`. Replacement is a specification notation for the resulting local choice, not a chosen interaction design.
- **Preconditions:** the hierarchy stays fixed; the change is otherwise permitted by the domain. For a non-root node, requests that newly select a capability currently ineffective at its parent are **outside this contract pending OQ-005**. Keeping an already-selected suspended capability is not a new selection. Root catalog membership changes and selection defaults also remain outside the reviewed contract pending clarification.
- **Output:** an after-snapshot, exposing the resulting configured and effective sets. The before-snapshot is only a specification input for comparison.
- **Postconditions:** `C_after(t) = S`; for all `n != t`, `C_after(n) = C_before(n)`. Re-derive all effective sets using the after-state equations. The target and descendants therefore obey every ancestor restriction without losing their own configuration. Effective sets outside the target subtree are unchanged. The hierarchy is unchanged; effects on unmodeled runtime state are not specified here (OQ-005).
- **Suspension case:** omitting a previously selected capability from `S` makes it ineffective at `t` and every descendant, preserving every descendant's selection (SC-004).
- **Restoration case:** adding it back makes it effective at exactly those nodes whose whole root path selects it (SC-005). No separate restore operation or automatic descendant reconfiguration is needed.
- **Verification:** both Gherkin scenarios. CEL applies to each unchanged **non-root descendant**, using its actual after-state parent effective set. Its preservation clauses must **not** be applied to the edited target when its configuration changes.

The transformation defines the outcome of an admissible edit, not a total decision procedure for accepting any request. Whether owners may initially select unavailable capabilities, and what happens to ongoing use or existing data, remain [OQ-005](../discovery/open-questions.md). Those decisions must not be inferred from these equations. Root evaluation is covered; changing the root catalog is not thereby approved.

## Functional artifacts

**Type**: SECTION

[capabilities.feature](capabilities.feature) · [capabilities.yaml](capabilities.yaml)
