# Implementation evidence migrated from functional artifacts

These are the existing implementation annotations, relocated verbatim (apart from relative links) from requirements and decisions. They are historical verification claims, not functional obligations. The detailed verification records remain in the corresponding specification documents. This record is pending review for consolidation; do not infer new verification.

## RF-001

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for bounded in-memory create/inspect, duplicate-identity and missing-identity Error rejection with entire input preservation, and event-independent community lifetime. Otherwise valid snapshots and creation eligibility remain unverified caller obligations; [code](../implementation/domain/communities.ts), [executable tests](../implementation/domain/communities.test.ts), [Gherkin](../model/specification/communities.feature), [CEL](../model/specification/communities.yaml), [verification evidence and limits](../model/specification/communities.md#community-implementation-and-conformance-evidence). No storage or restart durability is claimed.

## RF-002

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for bounded in-memory idempotent subscribe and read-only membership inspection, unique pairs, and missing-community Error rejection with entire input preservation. Otherwise valid snapshots and eligibility remain unverified caller obligations; [code](../implementation/domain/subscriptions.ts), [executable acceptance tests](../implementation/domain/subscriptions.test.ts), [domain contracts](../model/specification/subscriptions.md#community-subscription-contracts), [Gherkin](../model/specification/subscriptions.feature), [CEL](../model/specification/subscriptions.yaml) and [verification evidence/limits](../model/specification/subscriptions.md#subscription-implementation-and-conformance-evidence). No user management, authentication, unsubscribe, notifications, storage or infrastructure is implemented.

## RF-003

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for creation and inspection without events, including the RF-001 identity rejection contract and entire input preservation. Otherwise valid snapshots and creation eligibility remain unverified caller obligations; [code](../implementation/domain/communities.ts), [executable tests](../implementation/domain/communities.test.ts), [Gherkin](../model/specification/communities.feature), [CEL](../model/specification/communities.yaml), [verification evidence and limits](../model/specification/communities.md#community-implementation-and-conformance-evidence). No event association/removal operation or broader lifecycle policy is claimed.

## RF-004

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for bounded in-memory incorporation, including plain Error rejection of duplicate event identity or nonexistent community with entire input preservation; otherwise valid snapshots, actor-kind domain and eligibility remain unverified caller obligations. Successful incorporation retains fresh event identity, opaque description, one existing community and actor identity/kind. See the [domain contracts](../model/specification/events.md#event-incorporation-contracts), [Gherkin](../model/specification/events.feature), [CEL](../model/specification/events.yaml), [code](../implementation/domain/events.ts), [executable acceptance tests](../implementation/domain/events.test.ts) and [verification evidence/limits](../model/specification/events.md#event-implementation-and-conformance-evidence). Provenance implies neither ownership nor authorization. Incorporation establishes no schedule or social space; it preserves existing events including their optional schedules. Real-world duplicate-occurrence detection, storage and integration remain outside this contract; duplicate event identities are rejected; the community projection is iteration-local. [RF-010](../model/requirements/functional.md#rf-010) adds a separate scheduling operation.

## RF-005

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for the human-approved bounded in-memory add/inspect relation, including idempotence, unique pairs, missing-event plain Error rejection and entire input preservation. Otherwise valid snapshots and eligibility remain unverified caller obligations. See [contract](../model/specification/event-interest.md#event-interest-contract), [code](../implementation/domain/event-interest.ts), [acceptance tests](../implementation/domain/event-interest.test.ts), [Gherkin](../model/specification/event-interest.feature), [CEL](../model/specification/event-interest.yaml) and [conformance evidence/limits](../model/specification/event-interest.md#event-interest-implementation-and-conformance-evidence). No removal, expiry, deletion effects, notifications, participation or storage is implemented.

## RF-006

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for the human-approved bounded in-memory participation and contextual capability-use guard. Join requires an existing opened space and current access; leave is idempotent for an existing space; capability use requires participation, current access and an effective contextual capability. Actual rejection preserves all input state. See [contract](../model/specification/social-space-participation.md#social-space-participation-and-contextual-capability-use), [code](../implementation/domain/social-space-participation.ts), [acceptance tests](../implementation/domain/social-space-participation.test.ts), [Gherkin](../model/specification/social-space-participation.feature), [CEL](../model/specification/social-space-participation.yaml) and [conformance evidence/limits](../model/specification/social-space-participation.md#rf-006-participation-conformance). No concrete capability behavior, automatic joining, storage or lifecycle automation is implemented.

## RF-007

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for explicit caller-invoked removal of an existing scheduled event at/after its end, rejecting missing, unscheduled, invalid-time, early and still-associated events with plain Error and entire-input preservation. Success removes only the target event and its interest relations while retaining all unrelated supplied state. See [contract/evidence](../model/specification/events.md#completed-event-removal-contract), [code](../implementation/domain/event-removal.ts), [tests](../implementation/domain/event-removal.test.ts), [Gherkin](../model/specification/event-removal.feature) and [CEL](../model/specification/event-removal.yaml). RF-008/RF-016 remain separate; OQ-001 remains open.

## RF-008

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for explicit caller-invoked `removeSocialSpace`: removes the target space's participation, invitations, local access policy, direct ownership and capability node; rejects missing space, missing associated event and descendant hierarchy nodes with plain Error and entire-input preservation. Preserves its event, interests, communities, subscriptions and unrelated state; the approved RF-016 extension atomically increments only current participants' aggregate history, rejecting invalid affected counters or overflow. Caller readiness and authorization remain unverified. See [contract/evidence](../model/specification/social-spaces.md#rf-008-ephemeral-context-removal), [operation](../implementation/domain/ephemeral-context-removal.ts), [acceptance tests](../implementation/domain/ephemeral-context-removal.test.ts), [Gherkin/CEL](../model/specification/ephemeral-context-removal.feature) and [shared executable cases](conformance/ephemeral-context-removal.cases.ts). RF-016 extends the previous history-preservation behavior; OQ-001/OQ-004 remain open outside the approved boundaries.

## RF-010

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for the approved bounded in-memory scheduling transformation, including actual Error rejection of missing/already scheduled targets, non-safe-integer instants and invalid temporal ordering, with entire input-state preservation. Otherwise valid state and external eligibility remain unverified caller obligations; no broader invalid-state, lifecycle or clock behavior is claimed. See [contracts](../model/specification/scheduling.md#event-scheduling-contract), [model](../implementation/domain/events.ts), [Gherkin](../model/specification/scheduling.feature), [CEL](../model/specification/scheduling.yaml), [acceptance tests](../implementation/domain/scheduling.test.ts) and [review/evidence](../model/specification/scheduling.md#event-scheduling-functional-review).

## RF-011

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified by the RF-012 [model/operation](../implementation/domain/social-spaces.ts) and verified for the human-approved bounded independence: distinct identities even with equal event/creator data, per-space association/provenance, and preservation of all existing modeled state during creation. See [contracts](../model/specification/social-spaces.md#social-space-creation-contract), [Gherkin](../model/specification/social-spaces.feature), [CEL](../model/specification/social-spaces.yaml), [executable acceptance tests](../implementation/domain/social-spaces.test.ts), [OQ-016 approval](../model/discovery/open-questions.md#oq-016-rf-011-meaning-of-independent-social-spaces) and [conformance evidence/limits](../model/specification/social-spaces.md#independence-acceptance-verification). Independence of participation, capabilities, ownership and lifecycle remains outside this iteration; RF-012 now also enforces duplicate-space/missing-event Error rejection with entire input preservation; no broader mutation isolation or full-snapshot validation is claimed. Otherwise valid state, actor kind and eligibility remain unverified caller obligations.

## RF-012

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for bounded in-memory creation, including duplicate-space/missing-event Error rejection with entire input preservation, explicit independent creator provenance and no one-space-per-event restriction. Otherwise valid snapshots, actor-kind domain and eligibility remain unverified caller obligations. See [contracts](../model/specification/social-spaces.md#social-space-creation-contract), [code](../implementation/domain/social-spaces.ts), [acceptance tests](../implementation/domain/social-spaces.test.ts), [Gherkin](../model/specification/social-spaces.feature), [CEL](../model/specification/social-spaces.yaml) and [conformance evidence/limits](../model/specification/social-spaces.md#social-space-implementation-and-conformance-evidence). Automatic creation means an explicit automated-actor call, not an implemented trigger or scheduler. Other invalid-input outcomes and broader RF-011/RF-013 behavior are not claimed.

## RF-013

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for explicit bounded early opening, including missing-space, unscheduled-event, already-opened and invalid/late-time Error rejection with entire input preservation. See [contract](../model/specification/social-spaces.md#social-space-opening-contract), [domain model](../implementation/domain/social-spaces.ts), [acceptance tests](../implementation/domain/social-spaces.test.ts), [Gherkin](../model/specification/social-spaces.feature), [CEL](../model/specification/social-spaces.yaml) and [verification evidence](../model/specification/social-spaces.md#rf-013-early-opening-evidence). OQ-001 remains open for other lifecycle semantics.

## RF-014

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for bounded capability composition, including missing-target Error rejection with entire input preservation. Hierarchy validity and otherwise admissible/eligible edits remain unverified caller obligations; [code](../implementation/domain/capabilities.ts), [executable tests](../implementation/domain/capabilities.test.ts), [verification evidence and limits](../model/specification/capabilities.md#work-and-verification-record).

## RF-015

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified for the [human-approved bounded contract](../model/specification/ownership.md#bounded-ownership-contract): explicit composite actor ownership, direct/effective inspection, exact membership and owner-aware capability edits with actual plain Error rejection and entire input preservation. [Code](../implementation/domain/ownership.ts), [acceptance tests](../implementation/domain/ownership.test.ts), [Gherkin](../model/specification/ownership.feature), [CEL](../model/specification/ownership.yaml), [conformance evidence/limits](../model/specification/ownership.md#ownership-implementation-and-conformance-evidence). Nonempty owner sets, otherwise valid hierarchy and capability-edit admissibility remain unverified caller obligations. No owner management, malformed-state validation or application-wide authorization is claimed.

## RF-016

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented — verified atomic aggregate-history updates during RF-008 removal, including unique current participants, safe-integer limits, overflow rejection, repeat-removal rejection, input preservation and independence from removed contexts/events. See [contract/evidence](../model/specification/social-spaces.md#rf-008-ephemeral-context-removal), [model/operation](../implementation/domain/ephemeral-context-removal.ts), [acceptance tests](../implementation/domain/ephemeral-context-removal.test.ts), [Gherkin](../model/specification/ephemeral-context-removal.feature), [CEL](../model/specification/ephemeral-context-removal.yaml) and [native conformance](conformance/ephemeral-context-removal.test.ts).

## RF-017

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented and verified by the same bounded relation as [RF-005](../model/requirements/functional.md#rf-005), not a second following operation. See [contract](../model/specification/event-interest.md#event-interest-contract), [code](../implementation/domain/event-interest.ts), [tests](../implementation/domain/event-interest.test.ts), [Gherkin](../model/specification/event-interest.feature), [CEL](../model/specification/event-interest.yaml) and [evidence/limits](../model/specification/event-interest.md#event-interest-implementation-and-conformance-evidence). Otherwise valid snapshots and eligibility remain unverified caller obligations; no participation or notification behavior is claimed.

## RF-018

Source: [model/requirements/functional.md](../model/requirements/functional.md).

**Implementation:** Implemented for the approved bounded local invitation contract; [conformance evidence and limitations](../model/specification/restricted-access.md#restricted-access-conformance). No approval-request mechanism or ancestor policy composition is claimed.

## RN-003

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Partial at application scope; verified for the bounded subscription projection, including RF-002 missing-community rejection and complete input preservation. It establishes only thematic subscription, not interaction authority. No application-level social-interaction enforcement is claimed. [Contracts](../model/specification/subscriptions.md#community-subscription-contracts), [code](../implementation/domain/subscriptions.ts), [tests](../implementation/domain/subscriptions.test.ts), [Gherkin](../model/specification/subscriptions.feature), [CEL](../model/specification/subscriptions.yaml), [evidence/limits](../model/specification/subscriptions.md#subscription-implementation-and-conformance-evidence).

## RN-004

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for bounded creation: RF-012 rejects missing events/duplicate spaces with Error and entire input preservation, retaining an existing event reference on success. Otherwise valid snapshots and eligibility remain unverified caller obligations; deletion enforcement is not claimed. [Contracts](../model/specification/social-spaces.md#social-space-creation-contract), [code](../implementation/domain/social-spaces.ts), [tests](../implementation/domain/social-spaces.test.ts), [Gherkin](../model/specification/social-spaces.feature), [CEL](../model/specification/social-spaces.yaml), [evidence/limits](../model/specification/social-spaces.md#social-space-implementation-and-conformance-evidence).

## RN-005

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for bounded creation, including RF-012 identity rejection and entire input preservation. It retains explicit creator identity/kind independently of event provenance, without ownership or authority. Actor-kind validity and eligibility remain unverified caller obligations. [Contracts](../model/specification/social-spaces.md#social-space-creation-contract), [code](../implementation/domain/social-spaces.ts), [tests](../implementation/domain/social-spaces.test.ts), [Gherkin](../model/specification/social-spaces.feature), [CEL](../model/specification/social-spaces.yaml), [evidence/limits](../model/specification/social-spaces.md#social-space-implementation-and-conformance-evidence). No actor registry, organizer verification or provenance display is implemented.

## RN-006

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified with RF-012 [creation code](../implementation/domain/social-spaces.ts), extended [Gherkin](../model/specification/social-spaces.feature), [CEL](../model/specification/social-spaces.yaml) and [executable tests](../implementation/domain/social-spaces.test.ts): multiple distinct space identities may reference the same event and creator without merging or changing prior state. See [RF-011 conformance evidence/limits](../model/specification/social-spaces.md#independence-acceptance-verification) and [OQ-016 approval](../model/discovery/open-questions.md#oq-016-rf-011-meaning-of-independent-social-spaces). RF-012 now also enforces duplicate-space/missing-event Error rejection with entire input preservation. Otherwise valid state, actor kind and eligibility remain unverified caller obligations; independence of participation, capabilities, ownership and lifecycle is not claimed.

## RN-007

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for both human and automated actors using the same bounded create transformation, including RF-012 identity rejection and entire input preservation. Otherwise valid snapshots, actor-kind domain and eligibility remain unverified caller obligations. [Contracts](../model/specification/social-spaces.md#social-space-creation-contract), [code](../implementation/domain/social-spaces.ts), [tests](../implementation/domain/social-spaces.test.ts), [Gherkin](../model/specification/social-spaces.feature), [CEL](../model/specification/social-spaces.yaml), [evidence/limits](../model/specification/social-spaces.md#social-space-implementation-and-conformance-evidence). Automatic triggers, authorization, opening and lifecycle behavior remain outside scope.

## RN-009

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for bounded hierarchies, including RF-014 missing-target Error rejection with entire input preservation. Hierarchy validity and external eligibility remain unverified caller obligations; [code](../implementation/domain/capabilities.ts), [executable tests](../implementation/domain/capabilities.test.ts), [CEL verification evidence](../model/specification/capabilities.md#work-and-verification-record).

## RN-010

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for admissible local selection edits and missing-target Error rejection with entire input preservation. Hierarchy validity, edit admissibility and eligibility remain unverified caller obligations; OQ-005 remains open. [Code](../implementation/domain/capabilities.ts), [executable tests](../implementation/domain/capabilities.test.ts), [verification evidence and limits](../model/specification/capabilities.md#work-and-verification-record).

## RN-011

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for existing sibling nodes and RF-014 missing-target Error rejection with entire input preservation. Hierarchy validity, edit admissibility and eligibility remain unverified caller obligations; [code](../implementation/domain/capabilities.ts), [executable tests](../implementation/domain/capabilities.test.ts), [verification evidence](../model/specification/capabilities.md#work-and-verification-record).

## RN-012

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for configuration preservation, effective-set suspension/restoration and RF-014 missing-target Error rejection with entire input preservation, not runtime effects. Hierarchy validity, edit admissibility and eligibility remain unverified caller obligations; [code](../implementation/domain/capabilities.ts), [executable tests](../implementation/domain/capabilities.test.ts), [CEL verification evidence](../model/specification/capabilities.md#work-and-verification-record).

## RN-013

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for explicit multiple composite actor owners and set semantics in the [bounded RF-015 contract](../model/specification/ownership.md#bounded-ownership-contract). Nonempty direct-owner sets are an unverified caller obligation, not enforced validation. [Code](../implementation/domain/ownership.ts), [tests](../implementation/domain/ownership.test.ts), [Gherkin](../model/specification/ownership.feature), [CEL](../model/specification/ownership.yaml), [evidence/limits](../model/specification/ownership.md#ownership-implementation-and-conformance-evidence). Owner management remains excluded.

## RN-014

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for root-to-target authority union, composite actor membership and bounded owner-aware local configuration in the [RF-015 contract](../model/specification/ownership.md#bounded-ownership-contract). [Code](../implementation/domain/ownership.ts), [tests](../implementation/domain/ownership.test.ts), [Gherkin](../model/specification/ownership.feature), [CEL](../model/specification/ownership.yaml), [evidence/limits](../model/specification/ownership.md#ownership-implementation-and-conformance-evidence). Otherwise valid hierarchy/nonempty owner data remain unverified caller obligations; the RF-015 evidence covers bounded local configuration. The separately approved [RF-018 contract](../model/specification/restricted-access.md#restricted-access-contract) also reuses effective ownership for invitation management, not access bypass.

## RN-015

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for no upward/sibling authority and actual rejection of corresponding edit attempts with entire input preservation in the [bounded RF-015 contract](../model/specification/ownership.md#bounded-ownership-contract). [Code](../implementation/domain/ownership.ts), [tests](../implementation/domain/ownership.test.ts), [Gherkin](../model/specification/ownership.feature), [CEL](../model/specification/ownership.yaml), [evidence/limits](../model/specification/ownership.md#ownership-implementation-and-conformance-evidence). Hierarchy/owner data validity remain unverified caller obligations; no application-wide authorization is claimed.

## RN-016

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for bounded subscribe/inspect, including RF-002 missing-community rejection and entire input preservation; no participation input or state is required. The separately implemented RF-006 participation operations do not alter subscriptions. See [subscription evidence](../model/specification/subscriptions.md#subscription-implementation-and-conformance-evidence) and [participation evidence](../model/specification/social-space-participation.md#rf-006-participation-conformance). Otherwise valid snapshots and eligibility remain unverified caller obligations.

## RN-017

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified by RF-006: join does not inspect or require community subscriptions, and all participation transitions preserve subscription state. See [contract](../model/specification/social-space-participation.md#social-space-participation-and-contextual-capability-use) and [evidence](../model/specification/social-space-participation.md#rf-006-participation-conformance).

## RN-018

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified by RF-006: joining creates only a user-space participation pair; subscription state is preserved unchanged. See [contract](../model/specification/social-space-participation.md#social-space-participation-and-contextual-capability-use) and [evidence](../model/specification/social-space-participation.md#rf-006-participation-conformance).

## RN-020

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for the [RF-005 approved bounded relation](../model/requirements/functional.md#rf-005), including unique pairs, idempotence and actual missing-event Error rejection with entire input preservation. See [code](../implementation/domain/event-interest.ts), [tests](../implementation/domain/event-interest.test.ts), [Gherkin](../model/specification/event-interest.feature), [CEL](../model/specification/event-interest.yaml) and [evidence/limits](../model/specification/event-interest.md#event-interest-implementation-and-conformance-evidence). Otherwise valid snapshots and eligibility remain unverified caller obligations.

## RN-021

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified by [RF-005/RF-017's single relation](../model/requirements/functional.md#rf-005) without requiring or creating participation. See [code](../implementation/domain/event-interest.ts), [tests](../implementation/domain/event-interest.test.ts), [Gherkin](../model/specification/event-interest.feature), [CEL](../model/specification/event-interest.yaml) and [evidence/limits](../model/specification/event-interest.md#event-interest-implementation-and-conformance-evidence). Participation itself is not implemented; caller obligations remain unverified.

## RN-022

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Partial: verified subscription operations establish only the requested thematic relation ([RF-002 evidence](../model/specification/subscriptions.md#subscription-implementation-and-conformance-evidence)); event-interest add/inspect establish only the requested event relation ([RF-005 evidence](../model/specification/event-interest.md#event-interest-implementation-and-conformance-evidence)); RF-006 participation establishes only the requested user-space pair, requires neither relation, and preserves both as supplied state. All three are independently represented; this is bounded domain-level evidence, not full bidirectional application-level independence or application-wide enforcement. See [RF-006 contract and evidence](../model/specification/social-space-participation.md#social-space-participation-and-contextual-capability-use). Otherwise valid snapshots and eligibility remain unverified caller obligations.

## RN-023

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for RF-007's approved bounded explicit removal: the target event and its interest relations are removed together; rejection preserves all input state. See [contract/evidence](../model/specification/events.md#completed-event-removal-contract) and [code/tests](../implementation/domain/event-removal.ts).

## RN-024

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented and verified for identical admissible capability edits by direct and inherited composite owners, retaining ancestor capability constraints and complete frames in the [bounded RF-015 contract](../model/specification/ownership.md#bounded-ownership-contract). [Code](../implementation/domain/ownership.ts), [tests](../implementation/domain/ownership.test.ts), [Gherkin](../model/specification/ownership.feature), [CEL](../model/specification/ownership.yaml), [evidence/limits](../model/specification/ownership.md#ownership-implementation-and-conformance-evidence). Nonempty owner data, otherwise valid hierarchy and capability-edit admissibility remain unverified caller obligations; OQ-005 remains open.

## RN-026

Source: [model/requirements/business-rules.md](../model/requirements/business-rules.md).

**Implementation:** Implemented for optional local Social Space access; [RF-018 bounded conformance and limitations](../model/specification/restricted-access.md#restricted-access-conformance).

## DD-001

Source: [model/decisions/001-event-centric-social.md](../model/decisions/001-event-centric-social.md).

**Implementation:** Implemented for the bounded in-memory RF-001/RF-003 create/inspect slice only; [code](../implementation/domain/communities.ts), [executable tests](../implementation/domain/communities.test.ts), [verification evidence and limits](../model/specification/communities.md#community-implementation-and-conformance-evidence). Discovery, subscriptions and social-interaction enforcement remain outside this slice.

## DD-003

Source: [model/decisions/003-capability-composition.md](../model/decisions/003-capability-composition.md).

**Implementation:** Implemented for the bounded capability-composition scope; [code](../implementation/domain/capabilities.ts), [executable tests](../implementation/domain/capabilities.test.ts), [verification evidence and limits](../model/specification/capabilities.md#work-and-verification-record).

## DD-006

Source: [model/decisions/006-independent-user-relations.md](../model/decisions/006-independent-user-relations.md).

**Implementation:** Partial: bounded in-memory community subscription ([evidence](../model/specification/subscriptions.md#subscription-implementation-and-conformance-evidence)), event interest/following ([contract](../model/specification/event-interest.md#event-interest-contract), [evidence](../model/specification/event-interest.md#event-interest-implementation-and-conformance-evidence)) and RF-006 participation/contextual capability eligibility ([contract](../model/specification/social-space-participation.md#social-space-participation-and-contextual-capability-use), [evidence](../model/specification/social-space-participation.md#rf-006-participation-conformance)) are implemented and verified for their approved bounded contracts. Full application-level independence/enforcement, relation removal beyond approved leave, and concrete capability behavior remain unimplemented.
