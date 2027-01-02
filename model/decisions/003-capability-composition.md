# DD-003 — Hierarchical capability composition

**Grammar**: @traceability

## Context

**Type**: SECTION

Different communities, events and social spaces may require different contextual capabilities.

## Decision

**Type**: DOMAIN_DECISION \
**UID**: DD-003 \
**Status**: Accepted

Capabilities are selected hierarchically. A descendant cannot enable a capability that is ineffective at any ancestor. A change to an ancestor suspends affected descendant capabilities while preserving local configuration.

## Alternatives

**Type**: SECTION

Free selection from any ancestor; transitive restriction. On removal: Restrict, Cascade or Suspend. Selected: transitive restriction and Suspend.

## Trace

**Type**: SECTION

DP-004–005, RF-014, RN-008–012.

Human approved transitive composition and explicitly selected Suspend.

Derived [domain state and operation contracts](../specification/capabilities.md#capability-composition-accepted-dd-003) and [specification review / acceptance derivations](../specification/capabilities.md#capability-contract-review) now have a provisionally approved bounded TypeScript model and implementation. The subsequent human-approved RF-014 v0.3 clarification adds plain `Error` rejection of nonexistent target nodes in both operations, with entire input preservation. It does not close OQ-005, validate whole hierarchies or approve additional capability behavior; otherwise valid hierarchies and admissible/eligible edits remain unverified caller obligations.
