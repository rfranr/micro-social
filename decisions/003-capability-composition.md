# DD-003 — Hierarchical capability composition

Status: Accepted

## Context
Different communities, events and social spaces may require different contextual capabilities.

## Decision
Capabilities are selected hierarchically. A descendant cannot enable a capability that is ineffective at any ancestor. A change to an ancestor suspends affected descendant capabilities while preserving local configuration.

## Alternatives
Free selection from any ancestor; transitive restriction. On removal: Restrict, Cascade or Suspend. Selected: transitive restriction and Suspend.

## Trace
DP-004–005, RF-014, RN-008–012.

Human approved transitive composition and explicitly selected Suspend.

DD-003 structured specification: [traceability and original excerpt](../specification/requirements.md).
