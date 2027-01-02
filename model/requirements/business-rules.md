# Business rules

**Grammar**: @traceability

Only Accepted rules constitute the current baseline. Derived rules are plausible consequences to confirm before normative formalization.

## RN-001

**Type**: BUSINESS_RULE \
**UID**: RN-001 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

Every social interaction is scoped to an event-associated Social Space.

## RN-002

**Type**: BUSINESS_RULE \
**UID**: RN-002 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

Interacting users share the relevant Social Space.

## RN-003

**Type**: BUSINESS_RULE \
**UID**: RN-003 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`

A community subscription alone does not enable social interaction.

## RN-004

**Type**: BUSINESS_RULE \
**UID**: RN-004 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

Every Social Space is associated with an Event.

## RN-005

**Type**: BUSINESS_RULE \
**UID**: RN-005 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

Every Social Space has an identifiable creator.

## RN-006

**Type**: BUSINESS_RULE \
**UID**: RN-006 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

An Event may have multiple Social Spaces.

## RN-007

**Type**: BUSINESS_RULE \
**UID**: RN-007 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

Social Space creation may be automatic or human-initiated.

## RN-008

**Type**: BUSINESS_RULE \
**UID**: RN-008 \
**Status**: Derived
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

The Platform provides a catalog of capabilities.

## RN-009

**Type**: BUSINESS_RULE \
**UID**: RN-009 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

Effective capabilities cannot exceed effective capabilities of the immediate parent or any ancestor.

Derived [invariants and contracts](../specification/capabilities.md#invariants); [acceptance tests and properties](../specification/capabilities.md#derived-acceptance-tests) (bounded TypeScript model provisionally approved; OQ-005 remains open).

## RN-010

**Type**: BUSINESS_RULE \
**UID**: RN-010 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

Nodes may compose a local selection of available capabilities.

## RN-011

**Type**: BUSINESS_RULE \
**UID**: RN-011 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

Sibling spaces can have distinct capability selections.

## RN-012

**Type**: BUSINESS_RULE \
**UID**: RN-012 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

Ancestor restrictions suspend effective capabilities without erasing descendant configuration.

Derived [selection-change contract](../specification/capabilities.md#change-a-local-capability-selection); [acceptance tests and properties](../specification/capabilities.md#derived-acceptance-tests) (bounded TypeScript model provisionally approved; OQ-005 remains open).

## RN-013

**Type**: BUSINESS_RULE \
**UID**: RN-013 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-004` \
  **Role**: `Decision basis`

A node can have one or multiple direct owners.

## RN-014

**Type**: BUSINESS_RULE \
**UID**: RN-014 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-004` \
  **Role**: `Decision basis`

Owners have authority over their node and its descendants.

## RN-015

**Type**: BUSINESS_RULE \
**UID**: RN-015 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-004` \
  **Role**: `Decision basis`

Authority does not propagate upward or to siblings outside the owned subtree.

## RN-016

**Type**: BUSINESS_RULE \
**UID**: RN-016 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

Subscription does not require social participation.

## RN-017

**Type**: BUSINESS_RULE \
**UID**: RN-017 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `RF-006` \
  **Role**: `Constrains requirement`

Participation does not require thematic subscription.

## RN-018

**Type**: BUSINESS_RULE \
**UID**: RN-018 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `RF-006` \
  **Role**: `Constrains requirement`

Participation does not automatically subscribe the user.

## RN-019

**Type**: BUSINESS_RULE \
**UID**: RN-019 \
**Status**: Derived
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

Unsubscribing does not itself terminate participation.

## RN-020

**Type**: BUSINESS_RULE \
**UID**: RN-020 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

Users may express interest in events.

## RN-021

**Type**: BUSINESS_RULE \
**UID**: RN-021 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

Event interest enables event following without social participation.

## RN-022

**Type**: BUSINESS_RULE \
**UID**: RN-022 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

Subscription, event interest and participation are independent.

## RN-023

**Type**: BUSINESS_RULE \
**UID**: RN-023 \
**Status**: Derived
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

Event deletion removes its interest relationships.

## RN-024

**Type**: BUSINESS_RULE \
**UID**: RN-024 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-004` \
  **Role**: `Decision basis`

Direct and inherited owners have equal local configuration authority.

## RN-025

**Type**: BUSINESS_RULE \
**UID**: RN-025 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-005` \
  **Role**: `Decision basis`

Persistent individual activity summaries are permitted; contextual social activity remains ephemeral.

## RN-026

**Type**: BUSINESS_RULE \
**UID**: RN-026 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-007` \
  **Role**: `Decision basis`

Restricted access is optional. For the [approved RF-018 slice](../../verification/reviews/restricted-access-review.md), local Social Space policies are open or invitation-only; no policy means open. This does not approve ancestor policy composition (RN-027).

[Gherkin](../specification/restricted-access.feature), [CEL](../specification/restricted-access.yaml).

## RN-027

**Type**: BUSINESS_RULE \
**UID**: RN-027 \
**Status**: Proposed
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-007` \
  **Role**: `Decision basis`

Descendants cannot relax ancestral visibility or access constraints; precise policy composition requires approval.

## Notes

**Type**: SECTION

The earlier IDs RN-001–023 and RF-001–010 are retained where practical; wording reflects the latest agreed domain vocabulary. No invariant has yet been formally verified.
