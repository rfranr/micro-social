# Functional requirements

**Grammar**: @traceability

Baseline statuses: **Accepted** for explicit intent or approval, **Derived** for interpretations requiring review, **Proposed** for pending detail. Earlier conversational descriptions have been reconciled with later decisions.

## RF-001

**UID**: RF-001 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for bounded in-memory create/inspect, duplicate-identity and missing-identity Error rejection with entire input preservation, and event-independent community lifetime. Otherwise valid snapshots and creation eligibility remain unverified caller obligations; [code](../domain/communities.ts), [executable tests](../domain/communities.test.ts), [Gherkin](../specification/communities.feature), [CEL](../specification/communities.yaml), [verification evidence and limits](../specification/communities.md#community-implementation-and-conformance-evidence). No storage or restart durability is claimed.

Support persistent thematic communities. **Approved v0.3 clarification:** `createCommunity` rejects a duplicate community identity and `inspectCommunity` rejects a nonexistent community by throwing a plain `Error`; every rejection preserves the entire input state. Identity and theme strings remain opaque, including empty strings; no naming validation is added.

## RF-002

**UID**: RF-002 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for bounded in-memory idempotent subscribe and read-only membership inspection, unique pairs, and missing-community Error rejection with entire input preservation. Otherwise valid snapshots and eligibility remain unverified caller obligations; [code](../domain/subscriptions.ts), [executable acceptance tests](../domain/subscriptions.test.ts), [domain contracts](../specification/subscriptions.md#community-subscription-contracts), [Gherkin](../specification/subscriptions.feature), [CEL](../specification/subscriptions.yaml) and [verification evidence/limits](../specification/subscriptions.md#subscription-implementation-and-conformance-evidence). No user management, authentication, unsubscribe, notifications, storage or infrastructure is implemented.

Users may subscribe to communities. Subscribing is idempotent: if the user is already subscribed to that community, the operation succeeds without changing domain state. Each user-community pair has at most one subscription. **Approved v0.3 clarification:** both subscription and membership inspection reject a nonexistent community with a plain `Error`, preserving the entire input state. An absent subscription to an existing community returns `false`; opaque user/community identities, including empty strings, are not otherwise validated.

## RF-003

**UID**: RF-003 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for creation and inspection without events, including the RF-001 identity rejection contract and entire input preservation. Otherwise valid snapshots and creation eligibility remain unverified caller obligations; [code](../domain/communities.ts), [executable tests](../domain/communities.test.ts), [Gherkin](../specification/communities.feature), [CEL](../specification/communities.yaml), [verification evidence and limits](../specification/communities.md#community-implementation-and-conformance-evidence). No event association/removal operation or broader lifecycle policy is claimed.

Communities can exist without events.

## RF-004

**UID**: RF-004 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `VP-001` \
  **Role**: `Vision basis`

**Implementation:** Implemented and verified for bounded in-memory incorporation, including plain Error rejection of duplicate event identity or nonexistent community with entire input preservation; otherwise valid snapshots, actor-kind domain and eligibility remain unverified caller obligations. Successful incorporation retains fresh event identity, opaque description, one existing community and actor identity/kind. See the [domain contracts](../specification/events.md#event-incorporation-contracts), [Gherkin](../specification/events.feature), [CEL](../specification/events.yaml), [code](../domain/events.ts), [executable acceptance tests](../domain/events.test.ts) and [verification evidence/limits](../specification/events.md#event-implementation-and-conformance-evidence). Provenance implies neither ownership nor authorization. Incorporation establishes no schedule or social space; it preserves existing events including their optional schedules. Real-world duplicate-occurrence detection, storage and integration remain outside this contract; duplicate event identities are rejected; the community projection is iteration-local. [RF-010](#rf-010) adds a separate scheduling operation.

Users or automated agents can incorporate events.

**Approved bounded clarification:** incorporate a fresh caller-identified event with opaque descriptive text into one existing community, retaining opaque actor identity and kind (user or automated agent). Provenance implies neither ownership nor authorization. Both actor kinds use the same domain transformation; eligibility is external. No social space is required or created. The single-community projection is iteration-local, not a permanent global prohibition on multi-community associations. **Approved v0.3 clarification:** `incorporateEvent` rejects a duplicate event identity or a nonexistent community with a plain `Error`, preserving the entire input state. Identity/description strings remain opaque, including empty strings. Different fresh IDs for the same real-world occurrence are not deduplicated; that policy remains unspecified. No schedule is established by incorporation; RF-010 is a separate operation.

## RF-005

**UID**: RF-005 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for the human-approved bounded in-memory add/inspect relation, including idempotence, unique pairs, missing-event plain Error rejection and entire input preservation. Otherwise valid snapshots and eligibility remain unverified caller obligations. See [contract](../specification/event-interest.md#event-interest-contract), [code](../domain/event-interest.ts), [acceptance tests](../domain/event-interest.test.ts), [Gherkin](../specification/event-interest.feature), [CEL](../specification/event-interest.yaml) and [conformance evidence/limits](../specification/event-interest.md#event-interest-implementation-and-conformance-evidence). No removal, expiry, deletion effects, notifications, participation or storage is implemented.

Users may express interest in events independently of other relations. **Human-approved bounded clarification:** event interest and event-specific following are one relation; each user-event pair is unique and repeated interest succeeds unchanged. Add and inspect reject nonexistent events with plain `Error`, preserving the entire input; an absent pair in an existing event returns `false`. Neither subscription, participation nor schedule is required. Opaque identities including empty strings are accepted for existing events. Preserve all unrelated state and input snapshots; otherwise valid snapshots are an explicitly unverified caller obligation. See [OQ-017 approval](../discovery/open-questions.md#oq-017-rf-005rf-017-event-interest-contract).

## RF-006

**UID**: RF-006 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-007` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `RN-016` \
  **Role**: `Governing rule`
- **Type**: `Parent` \
  **ID**: `RN-022` \
  **Role**: `Governing rule`

**Implementation:** Implemented and verified for the human-approved bounded in-memory participation and contextual capability-use guard. Join requires an existing opened space and current access; leave is idempotent for an existing space; capability use requires participation, current access and an effective contextual capability. Actual rejection preserves all input state. See [contract](../specification/social-space-participation.md#social-space-participation-and-contextual-capability-use), [code](../domain/social-space-participation.ts), [acceptance tests](../domain/social-space-participation.test.ts), [Gherkin](../specification/social-space-participation.feature), [CEL](../specification/social-space-participation.yaml) and [conformance evidence/limits](../specification/social-space-participation.md#rf-006-participation-conformance). No concrete capability behavior, automatic joining, storage or lifecycle automation is implemented.

Users may participate in social spaces and use available contextual capabilities. **Human-approved bounded clarification:** see [OQ-009](../discovery/open-questions.md#oq-009-rf-006-participation-and-capability-use-clarification) and [DD-006](../decisions/006-independent-user-relations.md#social-space-participation-clarification).

## RF-007

**UID**: RF-007 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `OQ-001` \
  **Role**: `Open issue`
- **Type**: `Parent` \
  **ID**: `RN-023` \
  **Role**: `Governing rule`

**Implementation:** Implemented and verified for explicit caller-invoked removal of an existing scheduled event at/after its end, rejecting missing, unscheduled, invalid-time, early and still-associated events with plain Error and entire-input preservation. Success removes only the target event and its interest relations while retaining all unrelated supplied state. See [contract/evidence](../specification/events.md#completed-event-removal-contract), [code](../domain/event-removal.ts), [tests](../domain/event-removal.test.ts), [Gherkin](../specification/event-removal.feature) and [CEL](../specification/event-removal.yaml). RF-008/RF-016 remain separate; OQ-001 remains open.

Completed events are removed after their scheduled occurrence ends.

**Human-approved bounded clarification:** removal is an explicit caller-invoked operation. An existing scheduled event is eligible when safe-integer `referenceTime >= schedule.end`. Missing/unscheduled events, invalid reference instants, events not yet ended, and events with any associated social spaces reject with plain `Error` and preserve the entire input. Success removes the event and its RF-005/RN-023 event-interest relations while preserving communities, subscriptions, unrelated events, individual history and all other unrelated state. No cascade, timer, system clock or automatic lifecycle management. RF-008 and RF-016 remain separate iterations; OQ-001 remains open for other lifecycle semantics. See [contract and evidence](../specification/events.md#completed-event-removal-contract).

## RF-008

**UID**: RF-008 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-005` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for explicit caller-invoked `removeSocialSpace`: removes the target space's participation, invitations, local access policy, direct ownership and capability node; rejects missing space, missing associated event and descendant hierarchy nodes with plain Error and entire-input preservation. Preserves its event, interests, communities, subscriptions and unrelated state; the approved RF-016 extension atomically increments only current participants' aggregate history, rejecting invalid affected counters or overflow. Caller readiness and authorization remain unverified. See [contract/evidence](../specification/social-spaces.md#rf-008-ephemeral-context-removal), [operation](../domain/ephemeral-context-removal.ts), [acceptance tests](../domain/ephemeral-context-removal.test.ts), [Gherkin/CEL](../specification/ephemeral-context-removal.feature) and [shared executable cases](../specification/conformance/ephemeral-context-removal.cases.ts). RF-016 extends the previous history-preservation behavior; OQ-001/OQ-004 remain open outside the approved boundaries.

Event and social-space relationships are ephemeral and removed with their context.

## RF-009

**UID**: RF-009 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`

Subscribers can receive notifications about new or upcoming community events.

## RF-010

**UID**: RF-010 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for the approved bounded in-memory scheduling transformation, including actual Error rejection of missing/already scheduled targets, non-safe-integer instants and invalid temporal ordering, with entire input-state preservation. Otherwise valid state and external eligibility remain unverified caller obligations; no broader invalid-state, lifecycle or clock behavior is claimed. See [contracts](../specification/scheduling.md#event-scheduling-contract), [model](../domain/events.ts), [Gherkin](../specification/scheduling.feature), [CEL](../specification/scheduling.yaml), [acceptance tests](../domain/scheduling.test.ts) and [review/evidence](../specification/scheduling.md#event-scheduling-functional-review).

Events can be scheduled in the future.

**Human-approved bounded clarification:** separately schedule an existing unscheduled event using required start and end instants and an explicit reference instant, all JavaScript-safe-integer UTC Unix epoch milliseconds. At scheduling time, start is strictly after reference and end strictly after start. These conditions are enforced at the call, not restrictions requiring events to remain in the future as time progresses. Required end times are local to this iteration, not mandatory for all future event types. Preserve event identity, community association, description, original actor provenance, other events, community state and input snapshots. **Approved v0.3 clarification:** reject a nonexistent event, an already scheduled event, any non-safe-integer reference/start/end, start at or before reference, or end at or before start by throwing a simple `Error`. Rejection leaves the entire input state unchanged. `scheduleEvent` guarantees these checks; otherwise valid snapshots and external eligibility remain caller obligations with no implemented/verified production guarantor. Repeated scheduling/rescheduling is rejected, not an update operation. Other invalid-state outcomes, cancellation, lifecycle transitions, timers and automatic deletion remain outside scope. No domain operation reads the system clock.

## RF-011

**UID**: RF-011 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified by the RF-012 [model/operation](../domain/social-spaces.ts) and verified for the human-approved bounded independence: distinct identities even with equal event/creator data, per-space association/provenance, and preservation of all existing modeled state during creation. See [contracts](../specification/social-spaces.md#social-space-creation-contract), [Gherkin](../specification/social-spaces.feature), [CEL](../specification/social-spaces.yaml), [executable acceptance tests](../domain/social-spaces.test.ts), [OQ-016 approval](../discovery/open-questions.md#oq-016-rf-011-meaning-of-independent-social-spaces) and [conformance evidence/limits](../specification/social-spaces.md#independence-acceptance-verification). Independence of participation, capabilities, ownership and lifecycle remains outside this iteration; RF-012 now also enforces duplicate-space/missing-event Error rejection with entire input preservation; no broader mutation isolation or full-snapshot validation is claimed. Otherwise valid state, actor kind and eligibility remain unverified caller obligations.

One event can support multiple independent social spaces.

**Human-approved bounded clarification:** social spaces have distinct identities even when sharing the same event and creator. Each retains its own event association and creator provenance. Creating another space preserves all existing modeled state and input snapshots, under the otherwise-valid-state and external-eligibility caller obligations and the now-enforced RF-012 fresh-identity/existing-event checks. Independence of participation, capabilities, ownership and lifecycle remains subject to future functional iterations. No additional operation, full-snapshot validation, authorization, opening or storage behavior is implied. See [DD-002](../decisions/002-social-space.md#bounded-rf-011-clarification).

## RF-012

**UID**: RF-012 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for bounded in-memory creation, including duplicate-space/missing-event Error rejection with entire input preservation, explicit independent creator provenance and no one-space-per-event restriction. Otherwise valid snapshots, actor-kind domain and eligibility remain unverified caller obligations. See [contracts](../specification/social-spaces.md#social-space-creation-contract), [code](../domain/social-spaces.ts), [acceptance tests](../domain/social-spaces.test.ts), [Gherkin](../specification/social-spaces.feature), [CEL](../specification/social-spaces.yaml) and [conformance evidence/limits](../specification/social-spaces.md#social-space-implementation-and-conformance-evidence). Automatic creation means an explicit automated-actor call, not an implemented trigger or scheduler. Other invalid-input outcomes and broader RF-011/RF-013 behavior are not claimed.

Social spaces can be created automatically or by human actors, with identifiable provenance.

**Human-approved bounded clarification:** create a fresh caller-identified space associated with an existing event and explicit creator provenance, reusing existing actor identity/kind (`user` for humans including organizers; `automated-agent` for automatic/platform actors). Organizer is a role, not a new kind. Space creator provenance is independent of event incorporation provenance and implies neither ownership nor authority. **Approved v0.3 clarification:** `createSocialSpace` rejects a duplicate space identity or nonexistent event with a plain `Error`, preserving the entire input state. Empty/opaque identity strings remain valid. Otherwise valid state, actor kind and external eligibility remain caller obligations. Preserve all prior spaces, complete events and communities; impose no one-space-per-event restriction. Other invalid-input outcomes, authorization, ownership, participation, opening and lifecycle semantics remain outside this iteration. RF-011/RF-013 remain separate. See [OQ-015 approval](../discovery/open-questions.md#oq-015-rf-012-social-space-creation-semantics).

## RF-013

**UID**: RF-013 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for explicit bounded early opening, including missing-space, unscheduled-event, already-opened and invalid/late-time Error rejection with entire input preservation. See [contract](../specification/social-spaces.md#social-space-opening-contract), [domain model](../domain/social-spaces.ts), [acceptance tests](../domain/social-spaces.test.ts), [Gherkin](../specification/social-spaces.feature), [CEL](../specification/social-spaces.yaml) and [verification evidence](../specification/social-spaces.md#rf-013-early-opening-evidence). OQ-001 remains open for other lifecycle semantics.

A social space can open before the associated occurrence. **Human-approved bounded clarification:** opening is an explicit operation, not scheduling or automatic activation; it records caller-supplied safe-integer UTC epoch milliseconds as `openedAt` on the existing space. A scheduled associated event is required and `openedAt` must be strictly before its scheduled start. A plain `Error` is thrown for a nonexistent space, unscheduled associated event, already opened space, non-safe-integer opening instant or opening at/after occurrence start; each rejection preserves the entire input state. Success preserves all unrelated state, event data and creator provenance. The strict boundary applies only to this bounded early-opening operation and does not prohibit future opening policies. No clock read, pre-delta, automatic opening, closing, participation, cancellation or rescheduling is introduced.

## RF-014

**UID**: RF-014 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified for bounded capability composition, including missing-target Error rejection with entire input preservation. Hierarchy validity and otherwise admissible/eligible edits remain unverified caller obligations; [code](../domain/capabilities.ts), [executable tests](../domain/capabilities.test.ts), [verification evidence and limits](../specification/capabilities.md#work-and-verification-record).

Compose and suspend capabilities hierarchically. **Approved v0.3 clarification:** both capability inspection and local-selection change reject a nonexistent target node with a plain `Error`, preserving the entire input state. Empty/opaque node identities are not rejected when present. This does not authorize full-hierarchy validation or resolve OQ-005; newly selecting a parent-ineffective capability, root catalog changes and other edit-admissibility decisions retain their existing scope exclusions.

Derived [domain state and operation contracts](../specification/capabilities.md#capability-composition-accepted-dd-003); [specification review and acceptance derivations](../specification/capabilities.md#capability-contract-review) (bounded TypeScript model provisionally approved; OQ-005 remains open).

## RF-015

**UID**: RF-015 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-004` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `RN-013` \
  **Role**: `Governing rule`
- **Type**: `Parent` \
  **ID**: `RN-014` \
  **Role**: `Governing rule`
- **Type**: `Parent` \
  **ID**: `RN-015` \
  **Role**: `Governing rule`
- **Type**: `Parent` \
  **ID**: `RN-024` \
  **Role**: `Governing rule`

**Implementation:** Implemented and verified for the [human-approved bounded contract](../specification/ownership.md#bounded-ownership-contract): explicit composite actor ownership, direct/effective inspection, exact membership and owner-aware capability edits with actual plain Error rejection and entire input preservation. [Code](../domain/ownership.ts), [acceptance tests](../domain/ownership.test.ts), [Gherkin](../specification/ownership.feature), [CEL](../specification/ownership.yaml), [conformance evidence/limits](../specification/ownership.md#ownership-implementation-and-conformance-evidence). Nonempty owner sets, otherwise valid hierarchy and capability-edit admissibility remain unverified caller obligations. No owner management, malformed-state validation or application-wide authorization is claimed.

Nodes can have multiple owners with inherited authority.

**Human-approved bounded clarification:** direct ownership is explicit snapshot data; identity is `(kind, actorId)` reusing existing human/automated actor identity and kind. Effective authority is the union of direct ownership on the existing root-to-target governance path; no upward or sibling propagation. Direct and inherited owners have equal local configuration authority subject to existing capability constraints. An owner-aware capability edit rejects non-owners or missing targets with plain `Error`, preserving the entire input state; the actor-free capability transformation is preserved. Creator provenance never assigns ownership. Nonempty direct-owner sets, otherwise valid hierarchies and capability-edit admissibility remain documented, unverified caller obligations. No owner management, transfer, removal, authentication or application-wide authorization. OQ-005 and remaining OQ-007 questions stay open.

[Contracts](../specification/ownership.md#bounded-ownership-contract), [Gherkin](../specification/ownership.feature), [YAML + CEL](../specification/ownership.yaml), [model](../domain/ownership.ts), [acceptance tests](../domain/ownership.test.ts).

## RF-016

**UID**: RF-016 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-005` \
  **Role**: `Decision basis`

Preserve individual history summaries independently of removed social contexts.

**Implementation:** Implemented — verified atomic aggregate-history updates during RF-008 removal, including unique current participants, safe-integer limits, overflow rejection, repeat-removal rejection, input preservation and independence from removed contexts/events. See [contract/evidence](../specification/social-spaces.md#rf-008-ephemeral-context-removal), [model/operation](../domain/ephemeral-context-removal.ts), [acceptance tests](../domain/ephemeral-context-removal.test.ts), [Gherkin](../specification/ephemeral-context-removal.feature), [CEL](../specification/ephemeral-context-removal.yaml) and [native conformance](../specification/conformance/ephemeral-context-removal.test.ts).

**Human-approved bounded contract:** persist only a user ID and a nonnegative safe-integer aggregate count of removed Social Spaces in which that user was participating at removal time. Successful RF-008 removal atomically creates/increments one summary per unique current participant before deleting participation. Repeated removal rejects without incrementing again; any rejection (including counter overflow) preserves the entire input. Preserve existing counts except these increments and preserve unrelated summaries. Users who left before removal are not counted; this is not a count of every historical participation. Retain no event/space IDs, participant relationships, conversations, locations or other contextual data in summaries. This explicitly extends RF-008's previous history-preservation behavior. Reputation, ranking, retention periods, storage, privacy-management operations and additional history fields are excluded; OQ-004 remains open for those decisions.

## RF-017

**UID**: RF-017 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

**Implementation:** Implemented and verified by the same bounded relation as [RF-005](#rf-005), not a second following operation. See [contract](../specification/event-interest.md#event-interest-contract), [code](../domain/event-interest.ts), [tests](../domain/event-interest.test.ts), [Gherkin](../specification/event-interest.feature), [CEL](../specification/event-interest.yaml) and [evidence/limits](../specification/event-interest.md#event-interest-implementation-and-conformance-evidence). Otherwise valid snapshots and eligibility remain unverified caller obligations; no participation or notification behavior is claimed.

Offer event-specific following independently of participation and subscriptions. The human-approved bounded semantics and exclusions are authoritative in [RF-005](#rf-005) and [OQ-017](../discovery/open-questions.md#oq-017-rf-005rf-017-event-interest-contract).

## RF-018

**UID**: RF-018 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-007` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `RN-026` \
  **Role**: `Governing rule`

**Implementation:** Implemented for the approved bounded local invitation contract; [conformance evidence and limitations](../specification/restricted-access.md#restricted-access-conformance). No approval-request mechanism or ancestor policy composition is claimed.

Support optional restricted access, including invitation or approval mechanisms.

The [human-approved bounded contract](../docs/restricted-access-review.md#human-approved-continuation) selects local Social Space open/invitation-only access, explicit snapshot policies (absent means open), owner-managed user invitations, self-acceptance, idempotence and revocation. Owners have no implicit access bypass; eligibility is not participation. Approval requests, expiry, authentication and ancestor policy composition are excluded from this iteration. RN-027 remains Proposed.

[contract](../specification/restricted-access.md#restricted-access-contract), [Gherkin](../specification/restricted-access.feature), [CEL](../specification/restricted-access.yaml), [verification](../specification/restricted-access.md#restricted-access-conformance).

## RF-019

**UID**: RF-019 \
**Status**: Proposed
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `OQ-008` \
  **Role**: `Open issue`

Send event-specific change notifications to interested users; timing and preferences pending.

## Notes

Capability examples (not mandatory implementations): group chat, real-time participant map, venue floorplan, and live film comments.
