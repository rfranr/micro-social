# DD-006 — Independent user relations

## Decision

**UID**: DD-006 \
**Status**: Accepted

**Implementation:** Implemented only for bounded in-memory idempotent community subscription and membership inspection; [code](../domain/subscriptions.ts), [tests](../domain/subscriptions.test.ts), [Gherkin](../specification/subscriptions.feature), [CEL](../specification/subscriptions.yaml), [verification evidence/limits](../specification/README.md#subscription-implementation-and-conformance-evidence). Event Interest, Participation, unsubscribe and application-level access enforcement remain outside this slice.

Use Subscription for persistent thematic interest, Event Interest for temporary event following, and Participation for contextual social interaction. Establishing one relationship does not inherently establish the others.

## Community-subscription clarification

The human explicitly approved idempotent subscription in this iteration: subscribing an already subscribed user to the same community succeeds without changing domain state. A user-community pair has at most one subscription. The subsequent human-approved v0.3 clarification requires both subscribe and membership inspection to throw a plain `Error` for a nonexistent community, preserving the entire input state. An absent pair in an existing community returns `false`; repeated subscription still succeeds unchanged. This does not approve unsubscribe, user management, notifications or access-policy behavior.

Bounded [domain contracts](../docs/domain/policies.md#community-subscription-contracts), [Gherkin](../specification/subscriptions.feature), [CEL](../specification/subscriptions.yaml) and [review/evidence](../specification/README.md#community-subscription-functional-review) trace this clarification to RF-002 and OQ-013.

## Context
A user may follow a concert without socializing, or join a space without wanting ongoing thematic notifications.

## Trace
DP-002, RF-002, RF-005–006, RF-017, RN-016–023.

Human explicitly approved separating subscription and participation and adding Event Interest.
