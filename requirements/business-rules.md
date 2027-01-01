# Business rules

**Grammar**: @traceability

Only Accepted rules constitute the current baseline. Derived rules are plausible consequences to confirm before normative formalization.

## RN-001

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

**UID**: RN-003 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`

**Implementation:** Partial at application scope; verified for the bounded subscription projection, including RF-002 missing-community rejection and complete input preservation. It establishes only thematic subscription, not interaction authority. No application-level social-interaction enforcement is claimed. [Contracts](../specification/subscriptions.md#community-subscription-contracts), [code](../domain/subscriptions.ts), [tests](../domain/subscriptions.test.ts), [Gherkin](../specification/subscriptions.feature), [CEL](../specification/subscriptions.yaml), [evidence/limits](../specification/subscriptions.md#subscription-implementation-and-conformance-evidence).

A community subscription alone does not enable social interaction.

## RN-004

**UID**: RN-004 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for bounded creation: RF-012 rejects missing events/duplicate spaces with Error and entire input preservation, retaining an existing event reference on success. Otherwise valid snapshots and eligibility remain unverified caller obligations; deletion enforcement is not claimed. [Contracts](../specification/social-spaces.md#social-space-creation-contract), [code](../domain/social-spaces.ts), [tests](../domain/social-spaces.test.ts), [Gherkin](../specification/social-spaces.feature), [CEL](../specification/social-spaces.yaml), [evidence/limits](../specification/social-spaces.md#social-space-implementation-and-conformance-evidence).

Every Social Space is associated with an Event.

## RN-005

**UID**: RN-005 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for bounded creation, including RF-012 identity rejection and entire input preservation. It retains explicit creator identity/kind independently of event provenance, without ownership or authority. Actor-kind validity and eligibility remain unverified caller obligations. [Contracts](../specification/social-spaces.md#social-space-creation-contract), [code](../domain/social-spaces.ts), [tests](../domain/social-spaces.test.ts), [Gherkin](../specification/social-spaces.feature), [CEL](../specification/social-spaces.yaml), [evidence/limits](../specification/social-spaces.md#social-space-implementation-and-conformance-evidence). No actor registry, organizer verification or provenance display is implemented.

Every Social Space has an identifiable creator.

## RN-006

**UID**: RN-006 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified with RF-012 [creation code](../domain/social-spaces.ts), extended [Gherkin](../specification/social-spaces.feature), [CEL](../specification/social-spaces.yaml) and [executable tests](../domain/social-spaces.test.ts): multiple distinct space identities may reference the same event and creator without merging or changing prior state. See [RF-011 conformance evidence/limits](../specification/social-spaces.md#independence-acceptance-verification) and [OQ-016 approval](../discovery/open-questions.md#oq-016-rf-011-meaning-of-independent-social-spaces). RF-012 now also enforces duplicate-space/missing-event Error rejection with entire input preservation. Otherwise valid state, actor kind and eligibility remain unverified caller obligations; independence of participation, capabilities, ownership and lifecycle is not claimed.

An Event may have multiple Social Spaces.

## RN-007

**UID**: RN-007 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for both human and automated actors using the same bounded create transformation, including RF-012 identity rejection and entire input preservation. Otherwise valid snapshots, actor-kind domain and eligibility remain unverified caller obligations. [Contracts](../specification/social-spaces.md#social-space-creation-contract), [code](../domain/social-spaces.ts), [tests](../domain/social-spaces.test.ts), [Gherkin](../specification/social-spaces.feature), [CEL](../specification/social-spaces.yaml), [evidence/limits](../specification/social-spaces.md#social-space-implementation-and-conformance-evidence). Automatic triggers, authorization, opening and lifecycle behavior remain outside scope.

Social Space creation may be automatic or human-initiated.

## RN-008

**UID**: RN-008 \
**Status**: Derived
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

The Platform provides a catalog of capabilities.

## RN-009

**UID**: RN-009 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for bounded hierarchies, including RF-014 missing-target Error rejection with entire input preservation. Hierarchy validity and external eligibility remain unverified caller obligations; [code](../domain/capabilities.ts), [executable tests](../domain/capabilities.test.ts), [CEL verification evidence](../specification/capabilities.md#work-and-verification-record).

Effective capabilities cannot exceed effective capabilities of the immediate parent or any ancestor.

Derived [invariants and contracts](../specification/capabilities.md#invariants); [acceptance tests and properties](../specification/capabilities.md#derived-acceptance-tests) (bounded TypeScript model provisionally approved; OQ-005 remains open).

## RN-010

**UID**: RN-010 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for admissible local selection edits and missing-target Error rejection with entire input preservation. Hierarchy validity, edit admissibility and eligibility remain unverified caller obligations; OQ-005 remains open. [Code](../domain/capabilities.ts), [executable tests](../domain/capabilities.test.ts), [verification evidence and limits](../specification/capabilities.md#work-and-verification-record).

Nodes may compose a local selection of available capabilities.

## RN-011

**UID**: RN-011 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for existing sibling nodes and RF-014 missing-target Error rejection with entire input preservation. Hierarchy validity, edit admissibility and eligibility remain unverified caller obligations; [code](../domain/capabilities.ts), [executable tests](../domain/capabilities.test.ts), [verification evidence](../specification/capabilities.md#work-and-verification-record).

Sibling spaces can have distinct capability selections.

## RN-012

**UID**: RN-012 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for configuration preservation, effective-set suspension/restoration and RF-014 missing-target Error rejection with entire input preservation, not runtime effects. Hierarchy validity, edit admissibility and eligibility remain unverified caller obligations; [code](../domain/capabilities.ts), [executable tests](../domain/capabilities.test.ts), [CEL verification evidence](../specification/capabilities.md#work-and-verification-record).

Ancestor restrictions suspend effective capabilities without erasing descendant configuration.

Derived [selection-change contract](../specification/capabilities.md#change-a-local-capability-selection); [acceptance tests and properties](../specification/capabilities.md#derived-acceptance-tests) (bounded TypeScript model provisionally approved; OQ-005 remains open).

## RN-013

**UID**: RN-013 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-004` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for explicit multiple composite actor owners and set semantics in the [bounded RF-015 contract](../specification/ownership.md#bounded-ownership-contract). Nonempty direct-owner sets are an unverified caller obligation, not enforced validation. [Code](../domain/ownership.ts), [tests](../domain/ownership.test.ts), [Gherkin](../specification/ownership.feature), [CEL](../specification/ownership.yaml), [evidence/limits](../specification/ownership.md#ownership-implementation-and-conformance-evidence). Owner management remains excluded.

A node can have one or multiple direct owners.

## RN-014

**UID**: RN-014 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-004` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for root-to-target authority union, composite actor membership and bounded owner-aware local configuration in the [RF-015 contract](../specification/ownership.md#bounded-ownership-contract). [Code](../domain/ownership.ts), [tests](../domain/ownership.test.ts), [Gherkin](../specification/ownership.feature), [CEL](../specification/ownership.yaml), [evidence/limits](../specification/ownership.md#ownership-implementation-and-conformance-evidence). Otherwise valid hierarchy/nonempty owner data remain unverified caller obligations; the RF-015 evidence covers bounded local configuration. The separately approved [RF-018 contract](../specification/restricted-access.md#restricted-access-contract) also reuses effective ownership for invitation management, not access bypass.

Owners have authority over their node and its descendants.

## RN-015

**UID**: RN-015 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-004` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for no upward/sibling authority and actual rejection of corresponding edit attempts with entire input preservation in the [bounded RF-015 contract](../specification/ownership.md#bounded-ownership-contract). [Code](../domain/ownership.ts), [tests](../domain/ownership.test.ts), [Gherkin](../specification/ownership.feature), [CEL](../specification/ownership.yaml), [evidence/limits](../specification/ownership.md#ownership-implementation-and-conformance-evidence). Hierarchy/owner data validity remain unverified caller obligations; no application-wide authorization is claimed.

Authority does not propagate upward or to siblings outside the owned subtree.

## RN-016

**UID**: RN-016 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for bounded subscribe/inspect, including RF-002 missing-community rejection and entire input preservation; no participation input or state is required. The separately implemented RF-006 participation operations do not alter subscriptions. See [subscription evidence](../specification/subscriptions.md#subscription-implementation-and-conformance-evidence) and [participation evidence](../specification/social-space-participation.md#rf-006-participation-conformance). Otherwise valid snapshots and eligibility remain unverified caller obligations.

Subscription does not require social participation.

## RN-017

**UID**: RN-017 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `RF-006` \
  **Role**: `Constrains requirement`

**Implementation:** Implemented and verified by RF-006: join does not inspect or require community subscriptions, and all participation transitions preserve subscription state. See [contract](../specification/social-space-participation.md#social-space-participation-and-contextual-capability-use) and [evidence](../specification/social-space-participation.md#rf-006-participation-conformance).

Participation does not require thematic subscription.

## RN-018

**UID**: RN-018 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `RF-006` \
  **Role**: `Constrains requirement`

**Implementation:** Implemented and verified by RF-006: joining creates only a user-space participation pair; subscription state is preserved unchanged. See [contract](../specification/social-space-participation.md#social-space-participation-and-contextual-capability-use) and [evidence](../specification/social-space-participation.md#rf-006-participation-conformance).

Participation does not automatically subscribe the user.

## RN-019

**UID**: RN-019 \
**Status**: Derived
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

Unsubscribing does not itself terminate participation.

## RN-020

**UID**: RN-020 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for the [RF-005 approved bounded relation](functional.md#rf-005), including unique pairs, idempotence and actual missing-event Error rejection with entire input preservation. See [code](../domain/event-interest.ts), [tests](../domain/event-interest.test.ts), [Gherkin](../specification/event-interest.feature), [CEL](../specification/event-interest.yaml) and [evidence/limits](../specification/event-interest.md#event-interest-implementation-and-conformance-evidence). Otherwise valid snapshots and eligibility remain unverified caller obligations.

Users may express interest in events.

## RN-021

**UID**: RN-021 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified by [RF-005/RF-017's single relation](functional.md#rf-005) without requiring or creating participation. See [code](../domain/event-interest.ts), [tests](../domain/event-interest.test.ts), [Gherkin](../specification/event-interest.feature), [CEL](../specification/event-interest.yaml) and [evidence/limits](../specification/event-interest.md#event-interest-implementation-and-conformance-evidence). Participation itself is not implemented; caller obligations remain unverified.

Event interest enables event following without social participation.

## RN-022

**UID**: RN-022 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

**Implementation:** Partial: verified subscription operations establish only the requested thematic relation ([RF-002 evidence](../specification/subscriptions.md#subscription-implementation-and-conformance-evidence)); event-interest add/inspect establish only the requested event relation ([RF-005 evidence](../specification/event-interest.md#event-interest-implementation-and-conformance-evidence)); RF-006 participation establishes only the requested user-space pair, requires neither relation, and preserves both as supplied state. All three are independently represented; this is bounded domain-level evidence, not full bidirectional application-level independence or application-wide enforcement. See [RF-006 contract and evidence](../specification/social-space-participation.md#social-space-participation-and-contextual-capability-use). Otherwise valid snapshots and eligibility remain unverified caller obligations.

Subscription, event interest and participation are independent.

## RN-023

**UID**: RN-023 \
**Status**: Derived
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for RF-007's approved bounded explicit removal: the target event and its interest relations are removed together; rejection preserves all input state. See [contract/evidence](../specification/events.md#completed-event-removal-contract) and [code/tests](../domain/event-removal.ts).

Event deletion removes its interest relationships.

## RN-024

**UID**: RN-024 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-004` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for identical admissible capability edits by direct and inherited composite owners, retaining ancestor capability constraints and complete frames in the [bounded RF-015 contract](../specification/ownership.md#bounded-ownership-contract). [Code](../domain/ownership.ts), [tests](../domain/ownership.test.ts), [Gherkin](../specification/ownership.feature), [CEL](../specification/ownership.yaml), [evidence/limits](../specification/ownership.md#ownership-implementation-and-conformance-evidence). Nonempty owner data, otherwise valid hierarchy and capability-edit admissibility remain unverified caller obligations; OQ-005 remains open.

Direct and inherited owners have equal local configuration authority.

## RN-025

**UID**: RN-025 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-005` \
  **Role**: `Decision basis`

Persistent individual activity summaries are permitted; contextual social activity remains ephemeral.

## RN-026

**UID**: RN-026 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-007` \
  **Role**: `Decision basis`

**Implementation:** Implemented for optional local Social Space access; [RF-018 bounded conformance and limitations](../specification/restricted-access.md#restricted-access-conformance).

Restricted access is optional. For the [approved RF-018 slice](../docs/restricted-access-review.md), local Social Space policies are open or invitation-only; no policy means open. This does not approve ancestor policy composition (RN-027).

[Gherkin](../specification/restricted-access.feature), [CEL](../specification/restricted-access.yaml).

## RN-027

**UID**: RN-027 \
**Status**: Proposed
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-007` \
  **Role**: `Decision basis`

Descendants cannot relax ancestral visibility or access constraints; precise policy composition requires approval.

## Notes

The earlier IDs RN-001–023 and RF-001–010 are retained where practical; wording reflects the latest agreed domain vocabulary. No invariant has yet been formally verified.
