# DD-004 — Contextual ownership

**Grammar**: @traceability

## Decision

**Type**: DOMAIN_DECISION \
**UID**: DD-004 \
**Status**: Accepted

A node can have multiple direct owners. Authority is inherited by descendants through the governance hierarchy. Direct and inherited owners have equivalent authority over local configuration. Authority does not propagate to ancestors or sibling subtrees.

Creator, owner, effective authority and reputation are conceptually distinct. A superior owner seeking to enforce a capability restriction may change the superior node; effective capability composition handles its descendants.

## Approved bounded RF-015 clarification

**Type**: SECTION

The human approved explicit ownership snapshot data and an owner-aware local capability edit, reusing the existing single-parent governance hierarchy and capability transformation. Owner identity is the combination of actor kind (`user` or `automated-agent`) and `actorId`, reusing existing provenance identity/kind types but never deriving ownership from creator provenance. Equal IDs across kinds confer no authority on each other.

Non-owners and missing edit targets are rejected with plain `Error`, preserving the entire input state. Direct and inherited owners use the same local edit contract and remain subject to ancestor capability constraints. The actor-free lower-level transformation is preserved; no application-wide authorization is claimed. Nonempty explicit direct-owner sets, otherwise valid hierarchies and capability-edit admissibility remain unverified caller obligations.

[Approved contract](../specification/ownership.md#bounded-ownership-contract), [functional review/approval](../../verification/reviews/hierarchical-ownership-review.md), [Gherkin](../specification/ownership.feature) and [YAML + CEL](../specification/ownership.yaml). OQ-005 and remaining OQ-007 questions stay open. No ownership management, transfers, removal, authentication or RBAC is introduced.

## Alternatives

**Type**: SECTION

Global administrators only; direct owners only; inherited owners with precedence; inherited owners with equal local authority.

## Pending

**Type**: SECTION

Transfers, owner removal, organizer verification, exact permission actions and last-owner constraints.

## Trace

**Type**: SECTION

DP-006, RF-015, RN-013–015, RN-024.

Human proposed transitive node ownership and approved equal local authority.
