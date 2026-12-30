# DD-001 — Event-centric interaction

## Context
The product is a micro-social network organized around events. A thematic community may have no events but users still need to discover and receive notifications of new ones.

## Decision

**UID**: DD-001 \
**Status**: Accepted

Persistent thematic communities support discovery and subscriptions. Social interaction exists only within an event context, not independently within a thematic community.

## Bounded implementation clarification

The human approved RF-001/RF-003 as an in-memory domain slice: persistence refers to the functional lifecycle of communities independently of events, not storage durability. Storage, process-restart durability and infrastructure are outside this iteration; no database, repository abstraction or persistence adapter is approved. See the [domain contracts](../docs/domain/policies.md#persistent-community-contracts) and [specification review](../specification/README.md#persistent-community-readiness-review).

## Alternatives
Ephemeral event-only communities; persistent communities with general social channels. Neither is the selected model.

## Trace
VP-001, DP-001–002, RF-001–003, RF-009, RN-001–003.

Human approved persistent communities without events and explicitly restricted social connection to event scope.
