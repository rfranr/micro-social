# DD-006 — Independent user relations

## Decision

**UID**: DD-006 \
**Status**: Accepted

**Implementation:** Partial: bounded in-memory community subscription ([evidence](../specification/subscriptions.md#subscription-implementation-and-conformance-evidence)), event interest/following ([contract](../specification/event-interest.md#event-interest-contract), [evidence](../specification/event-interest.md#event-interest-implementation-and-conformance-evidence)) and RF-006 participation/contextual capability eligibility ([contract](../specification/social-space-participation.md#social-space-participation-and-contextual-capability-use), [evidence](../specification/social-space-participation.md#rf-006-participation-conformance)) are implemented and verified for their approved bounded contracts. Full application-level independence/enforcement, relation removal beyond approved leave, and concrete capability behavior remain unimplemented.

Use Subscription for persistent thematic interest, Event Interest for temporary event following, and Participation for contextual social interaction. Establishing one relationship does not inherently establish the others.

## Community-subscription clarification

The human explicitly approved idempotent subscription in this iteration: subscribing an already subscribed user to the same community succeeds without changing domain state. A user-community pair has at most one subscription. The subsequent human-approved v0.3 clarification requires both subscribe and membership inspection to throw a plain `Error` for a nonexistent community, preserving the entire input state. An absent pair in an existing community returns `false`; repeated subscription still succeeds unchanged. This does not approve unsubscribe, user management, notifications or access-policy behavior.

Bounded [domain contracts](../specification/subscriptions.md#community-subscription-contracts), [Gherkin](../specification/subscriptions.feature), [CEL](../specification/subscriptions.yaml) and [review/evidence](../specification/subscriptions.md#community-subscription-functional-review) trace this clarification to RF-002 and OQ-013.

## Event-interest clarification

The human explicitly approved the complete [OQ-017 bounded contract](../discovery/open-questions.md#oq-017--rf-005rf-017-event-interest-contract). [RF-005](../requirements/functional.md#rf-005) is authoritative for the single interest/following relation, unique pairs, explicit idempotence, missing-event Error rejection and preservation guarantees. This approval is independent of OQ-013's subscription approval. Notifications and deletion effects remain outside this iteration.

## Social-space participation clarification

The human explicitly approved the bounded RF-006 contract recorded in [OQ-009](../discovery/open-questions.md#oq-009--rf-006-participation-and-capability-use-clarification). Participation is an explicit unique user-space pair. Joining requires an existing opened space and current access; eligible repeats succeed unchanged. Leaving requires an existing space, removes participation, and absent-pair repeats succeed unchanged. A contextual capability-use guard requires participation, current access and membership in the space's effective capability set. No owner bypass applies. Access is recomputed for each use; revocation blocks use immediately without changing participation. Subscription and event interest remain independent. Invalid calls reject with plain `Error` and preserve state.

Concrete capability implementations, automatic joining, storage and lifecycle automation are excluded. This approval does not define moderation, reporting, consent, location sharing or concrete interaction behavior, and does not provide application-wide authentication or authorization.

## Context
A user may follow a concert without socializing, or join a space without wanting ongoing thematic notifications.

## Trace
DP-002, RF-002, RF-005–006, RF-017, RN-016–023.

Human explicitly approved separating subscription and participation and adding Event Interest.
