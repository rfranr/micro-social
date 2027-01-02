# RF-015 functional review — approved bounded continuation

## Baseline and authority

- Branch: `feature/hierarchical-ownership`, created from latest fetched `origin/main`, `980bb5d`.
- Methodology: beyond-codegen-framework v0.3, commit `f79f253b8f1804ff051c8698409542d38dc01ec0`; reviewed locally at that exact commit. No framework changes.
- Sources: [DD-004](../../model/decisions/004-contextual-ownership.md), [RF-015](../../model/requirements/functional.md#rf-015), [RN-013–015](../../model/requirements/business-rules.md#rn-013), [RN-024](../../model/requirements/business-rules.md#rn-024), [OQ-007](../../model/discovery/open-questions.md), existing [ownership equations](../../model/specification/ownership.md#ownership-accepted-dd-004) and [governance cardinalities](../../model/domain/relationships.md).
- The proposals below are the historical review submitted in commit `49e5c27`. The human approved bounded continuation with the clarifications in the next section. Proposals inconsistent with those clarifications are superseded; approval itself is not implementation evidence.

## Human-approved continuation

Both human and automated actors may be explicit owners. Reuse `EventProvenance` identity and kind: ownership identity is the **pair `(kind, actorId)`**, not actorId alone. Identical IDs of different kinds never confer authority on each other. Supply direct ownership explicitly as snapshot data; creator provenance assigns nothing. No owner-management operations.

Reuse the existing governance hierarchy. Effective authority is the union of direct ownership on the root-to-target path, without upward or sibling propagation. Direct and inherited owners have equal local configuration authority subject to existing capability constraints. Approve an owner-aware capability edit: reject non-owners or missing targets with plain `Error`, preserving the entire input; preserve the lower-level capability transformation.

Nonempty direct-owner sets, otherwise valid finite single-parent hierarchies, readonly use and capability-edit admissibility remain explicitly documented, unverified caller obligations. The approved bounded inspection/membership and missing-target semantics below apply, with composite actor identity replacing the proposed shared actor-ID namespace. Ownership management, transfers, removal, authentication and application-wide authorization remain excluded. OQ-005 and remaining OQ-007 questions stay open. Negative acceptance must exercise actor-kind collisions, creator-without-ownership, upward and sibling attempts against actual implementation.

See the [approved domain contract](../../model/specification/ownership.md#bounded-ownership-contract) and [ownership specifications](../../model/specification/ownership.feature).

## Already accepted

Multiple direct owners; authority is the union of direct ownership along the root-to-target path. Direct and inherited owners have equal local configuration authority. Authority never propagates upward or into a sibling subtree. Creator provenance, ownership, effective authority and reputation are distinct. An ancestor's capability restriction still constrains effective descendant capabilities; equal local authority does not override capability composition.

## Existing-model reuse and impact

[CapabilitySnapshot](../../implementation/domain/capabilities.ts) already provides opaque `NodeId`, configured capability sets and a finite single-parent governance hierarchy. Reuse that hierarchy as the only parent source, not a second ownership tree. Community/event/space projections are bounded records rather than complete governance nodes; do not automatically construct hierarchy nodes or assign owners when these records are created.

Existing identity conventions include opaque `UserId` in [subscriptions](../../implementation/domain/subscriptions.ts) and opaque `EventProvenance.actorId` plus actor kind in [events](../../implementation/domain/events.ts). They do not decide whether automated actors can own nodes or whether owner identity includes actor kind. This needs human clarification.

The existing capability edit is an actor-free transformation whose callers establish eligibility. Preserve its behavior and signature. A proposed owner-aware operation can reuse it rather than changing existing callers or adding an access-control framework.

## Historical approval request (superseded where clarified above)

1. **Owner subjects:** may owners be opaque actor IDs, reusing `EventProvenance['actorId']`, shared across human and automated actors, with no kind discriminator, registry or identity validation? This proposes a shared identity namespace, not identity inferred from provenance. Alternatively, should this iteration restrict ownership to existing `UserId` identities?
2. **Ownership input, not management:** may direct-owner sets be explicitly supplied as snapshot data, with read-only direct/effective ownership inspection and an owner-aware local capability-selection operation? Exclude add-owner, transfer, removal and initialization operations. Supplying data establishes no public owner-assignment privilege.
3. **Empty-owner boundary:** the accepted cardinality says one or more direct owners per node. May this be an otherwise-valid-snapshot caller obligation for this slice, leaving empty direct-owner sets outside the contract rather than inventing ownerless-node or last-owner rules? This includes requiring an explicit nonempty direct-owner set for every hierarchy node. A valid snapshot may still have no nodes; any requested target would then be missing. If nodes with no direct owners but inherited authority must be supported now, that needs explicit clarification of the existing cardinality.
4. **Observable equal authority:** may the new owner-aware capability edit succeed for any direct or inherited owner, using the existing admissible-edit contract, and throw plain `Error` for a non-owner or nonexistent target? Read-only ownership inspection would also throw plain `Error` for a missing node. For an existing target, membership inspection for an unrelated actor returns `false`. Preserve the existing actor-free capability operation as a lower-level transformation, not an ownership-enforcing entry point; no application-wide enforcement is claimed.
5. **Bounded guarantors and exclusions:** may otherwise valid finite single-parent hierarchies, complete nonempty owner sets, readonly input use and existing capability-edit admissibility remain caller obligations without an implemented/verified production guarantor? Operations would guarantee requested-target checks, ownership checks for owner-aware edits, exact authority derivation and state preservation, not full-snapshot validation. Opaque/empty identity strings remain valid when present. Exclude malformed snapshots, hierarchy mutation, concurrency, storage, authentication, RBAC, other privileges and unrelated open questions. OQ-005 capability-admissibility exclusions remain unchanged.

These proposals do not define ownership addition, transfer, removal, last-owner handling, precedence, organizer verification or privileges beyond the single demonstrated local configuration operation. OQ-007 remains open beyond any explicitly approved bounded clarification.

## Proposed acceptance and traceability plan

Following the recorded approval, update authoritative functional contracts, then develop Gherkin and YAML + CEL alongside TypeScript modeling. Derive executable acceptance tests before implementation, reusing existing tooling. Extend StrictDoc with DD-004 and ownership sources; add navigable links in both directions across requirements, rules, contracts, specifications, model, tests and evidence. No new dependencies, tooling or architectural layers.

| Coverage | Proposed executable evidence |
| --- | --- |
| Valid / multiple owners | Root and nested direct owners; all distinct co-owners retain authority; repeated identity on a path has set semantics; immediate and distant ancestor inheritance |
| Boundaries | Root has no inherited authority; one direct owner; leaf and deep paths; opaque/empty IDs; empty valid hierarchy gives missing-target rejection |
| Negative authority | Actual owner-aware edits by descendant-only, sibling-only and unrelated actors throw `Error`; no upward/sibling grant; creators without explicit ownership have no authority |
| Equal local authority | Direct and inherited owners produce the same admissible target edit; no precedence; higher-node capability restrictions still govern effectiveness |
| Invalid target | Actual inspection and owner-aware edit reject missing targets, including empty hierarchy, with entire input preservation |
| Postconditions / frames | Successful edit changes only target configured capabilities; preserve owner sets, hierarchy, ancestor/sibling/descendant configuration, provenance and supplied unrelated state; inspection changes nothing; every rejection preserves entire inputs and request |
| Regression | Existing capability transformations, event/space creation and creator provenance stay unchanged; creation never implicitly assigns ownership |
| Guarantors / limits | Clearly separate operation-enforced checks from unverified caller obligations; no malformed-snapshot rejection or full application authorization claim |

Use CEL against actual implementation results as well as positive/negative predicate fixtures. Predicate failure alone does not establish implementation rejection. Keep RF-015 and supporting rule Implementation metadata evidence-based; passing baseline checks below are not ownership acceptance evidence.

## Baseline verification (before ownership changes)

- `npm run verify`: passed — 53 domain tests, 30 specification tests, TypeScript compilation.
- `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`: passed — 10 regression tests.
- `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`: passed.
- `pip check` in both existing virtual environments: passed.

These checks concern unchanged main behavior. Rerun after approved implementation and record actual ownership conformance evidence before marking behavior implemented. No merge is requested or performed.
