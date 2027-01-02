# Ownership

## Ownership implementation and conformance evidence

**Functional review and approval:** [review](../../verification/reviews/hierarchical-ownership-review.md#human-approved-continuation), [RF-015](../requirements/functional.md#rf-015), [RN-013–015](../requirements/business-rules.md#rn-013), [RN-024](../requirements/business-rules.md#rn-024) and [DD-004](../decisions/004-contextual-ownership.md). Framework v0.3 at `f79f253b8f1804ff051c8698409542d38dc01ec0`. Human clarification supersedes actor-ID-only ownership: identity is `(kind, actorId)`.

**Bidirectional trace:** authoritative requirements/rules/decision ↔ [domain contract](ownership.md#bounded-ownership-contract) ↔ [Gherkin](ownership.feature) / [YAML + CEL](ownership.yaml) ↔ [TypeScript](../../implementation/domain/ownership.ts) ↔ [acceptance tests](../../implementation/domain/ownership.test.ts). All four source artifacts carry the same six nested UID ranges; the existing validator checks these, parses Gherkin and checks scenario/test-name correspondence. Gherkin is not step-bound. StrictDoc exports DD-004 and both ownership specification sources. No new dependency or tooling.

**Tests-first evidence:** commit `51e9e37` added the declaration-only TypeScript model and executable acceptance/conformance cases before runtime implementation. `node --test implementation/domain/ownership.test.ts` and `.venv/bin/python verification/validate.py OwnershipSpecificationTests` both failed because the declared edit had no runtime export; `npm run typecheck` passed. This is red-stage evidence, not conformance.

**Acceptance derivation:** the seven Gherkin scenarios map directly to seven executable Node cases: multiple human/automated direct and distant ancestor owners with identical edit results; actual rejection of upward/sibling/unrelated attempts; kind collisions in both directions; actual human/automated creator rejection with independent provenance; capability suspension without erased descendant selections; actual missing-target rejection for all three operations including an empty hierarchy; and root/deep/empty-ID/composite-set boundaries. Additional bounded enumeration covers every nonempty subset of four composite actors at three hierarchy nodes (15³ snapshots), checking each node against an independent explicit-path oracle and exercising authorized edits and actual non-owner rejection. Success/rejection tests compare entire input state and request; successful frames preserve owner data, hierarchy and all supplied event/community/space/subscription fields.

**Implementation:** commit `f2cd9b2` implements composite-pair set union over the existing capability parent chain. Read-only inspection returns direct/effective owners; membership compares both fields. The owner-aware edit enforces existence and ownership before delegating to the unchanged lower-level capability transformation, spreading supplied unrelated fields into the result. No parent model or permission framework is added.

**Independent conformance:** the Python validator evaluates YAML CEL against **1,680 actual Node observations: 240 ownership inspections, 240 membership observations, 54 successful edits and 1,146 actual plain Error rejections**. It independently derives path owners from explicit before-state data rather than using implementation observations as the authority oracle. Full deep captures check unchanged call inputs and requests, success frames, exact target selection and rejection preservation. Deliberately corrupting observations checks predicate sensitivity (lost/duplicate/wrong-kind authority, wrong membership, lost state, wrong configuration and missing Error) separately from actual implementation rejection.

**Verification:** `npm run verify` passed **61 Node acceptance/regression tests, 31 specification tests and TypeScript compilation**. The eight new Node cases include 3,375 bounded nonempty-owner snapshots and 50,625 actor/target membership plus edit-or-rejection checks; finite enumeration is not a formal proof. All 10 existing traceability-LSP regressions, StrictDoc export, both environment `pip check` commands and `git diff --check` passed. StrictDoc source HTML and requirement pages are inspected for six UIDs × two artifacts (12 ownership relationships) in both directions; no browser/editor integration is claimed. Initial export/LSP checks exposed source-convention issues: DD-004 metadata needed to be under its Decision heading, and an unannotated UID in the YAML introduction confused the regression query helper. Source formatting was corrected; no tooling/server or framework changes were needed. Implementation metadata is based on passing evidence, not specification approval alone.

**Guarantors and limits:** requested-target and ownership checks are operation responsibilities; nonempty explicit owner sets, valid finite single-parent hierarchies, actor kinds, readonly use and existing capability-edit admissibility remain unverified caller obligations with no verified production guarantor. No malformed-snapshot validation, owner management, removal, transfer, last-owner rule, authentication, RBAC, application-wide authorization or storage. Existing lower-level capability transformation is unchanged. OQ-005 and remaining OQ-007 questions stay open.


## Ownership — accepted (DD-004)

Let O(n) be direct owners and A(n) effective authority.

```text
A(root) = O(root)
A(n) = O(n) ∪ A(parent(n))
```

Effective owners have equivalent authority over local configuration. Authority follows descendants, not ancestors or sibling nodes. A superior owner can impose a restriction on a superior node rather than relying on local precedence. Creation, ownership and reputation are separate.

Privileges beyond the bounded local capability edit, transfers, delegation and dispute resolution remain open.

### Bounded ownership contract

Human-approved [RF-015](../requirements/functional.md#rf-015), [RN-013–015](../requirements/business-rules.md#rn-013), [RN-024](../requirements/business-rules.md#rn-024) and [DD-004](../decisions/004-contextual-ownership.md); [approval record](../../verification/reviews/hierarchical-ownership-review.md#human-approved-continuation). [Model](../../implementation/domain/ownership.ts), [Gherkin](ownership.feature), [YAML + CEL](ownership.yaml), [acceptance tests](../../implementation/domain/ownership.test.ts), [evidence](ownership.md#ownership-implementation-and-conformance-evidence).

**State:** reuse `CapabilitySnapshot` as `hierarchy`, with the existing `NodeId`, parent links and configured sets; `directOwners` maps those same node IDs to explicitly supplied owner collections. Do not duplicate parent links or derive them from community/event/space projections. `Owner` reuses `EventProvenance` identity/kind structurally: identity is exactly `(kind, actorId)`. Human and automated actors can own nodes; equal IDs across kinds are distinct. Collections have set semantics by that pair, not object identity or concatenated strings. Duplicate representations of the same pair add no authority. No owner record is inferred from provenance, subscriptions or participation.

**Caller obligations:** otherwise valid finite single-parent hierarchy (one root when nonempty, existing parents, acyclicity and configured sets), explicit nonempty direct-owner collections for every node, valid actor kinds, readonly snapshot use and existing capability-edit admissibility. These are unverified obligations with no implemented or verified production guarantor. No full-snapshot validation or behavior for ownerless/malformed snapshots is claimed. Empty hierarchy inspection/edit is a missing-target case. Identity strings remain opaque, including empty strings. No owner registry or new actor-kind model.

**Operations and enforced guarantees:**

- `inspectOwnership(snapshot, node)` returns direct owners `O(node)` and effective owners `A(node)`, with composite set semantics and no snapshot mutation. `hasLocalConfigurationAuthority(snapshot, node, actor)` returns exact membership in `A(node)`, including `false` for absent actors on existing nodes. Both throw plain `Error` for a nonexistent node, preserving all input state. Root authority is only its own direct set. No upward/sibling authority is included.
- `changeOwnedLocalCapabilitySelection(before, node, actor, selection)` checks requested-node existence and effective ownership, throwing plain `Error` for a missing node or non-owner before any changes. On success it reuses `changeLocalCapabilitySelection` with the same admissibility obligations; only the target's configured set changes to a copy of the selection. Direct/inherited owners have identical authority, with no precedence. Preserve hierarchy shape, all other configurations, all ownership, creator provenance, supplied unrelated snapshot fields, all input snapshots and the request. Rejection preserves the entire input state and request. Inspection is read-only. Runtime freezing and arbitrary caller mutation are not promised.
- Effective capabilities still use the existing intersection along the ancestor path; ownership never bypasses an ancestor restriction. Root catalog edits and newly selecting unavailable capabilities retain OQ-005 exclusions. The actor-free lower-level transformation stays unchanged and is not an ownership-enforcing boundary. Only the new operation enforces ownership; no authentication or application-wide authorization is claimed.

The RF-015 slice introduces no initialization, assignment/addition, removal, transfer, last-owner, ownership-management permissions, hierarchy mutation, concurrency, storage, access policy, RBAC or other privilege. The subsequent [RF-018 contract](restricted-access.md#restricted-access-contract) separately approves owner-managed invitations, reusing this authority without changing ownership operations. Existing creation operations remain unchanged and establish no ownership. OQ-005 and remaining OQ-007 questions stay open.



## Functional artifacts

[ownership.feature](ownership.feature) · [ownership.yaml](ownership.yaml)
