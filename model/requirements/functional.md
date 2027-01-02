# Functional requirements

**Grammar**: @traceability

Baseline statuses: **Accepted** for explicit intent or approval, **Derived** for interpretations requiring review, **Proposed** for pending detail. Earlier conversational descriptions have been reconciled with later decisions.

## RF-001

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-001 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DC-COMMUNITY` \
  **Role**: `Concerns concept`

Support persistent thematic communities. **Approved v0.3 clarification:** `createCommunity` rejects a duplicate community identity and `inspectCommunity` rejects a nonexistent community by throwing a plain `Error`; every rejection preserves the entire input state. Identity and theme strings remain opaque, including empty strings; no naming validation is added.

## RF-002

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-002 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DC-USER` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-COMMUNITY` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-SUBSCRIPTION` \
  **Role**: `Concerns concept`

Users may subscribe to communities. Subscribing is idempotent: if the user is already subscribed to that community, the operation succeeds without changing domain state. Each user-community pair has at most one subscription. **Approved v0.3 clarification:** both subscription and membership inspection reject a nonexistent community with a plain `Error`, preserving the entire input state. An absent subscription to an existing community returns `false`; opaque user/community identities, including empty strings, are not otherwise validated.

## RF-003

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-003 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DC-COMMUNITY` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-EVENT` \
  **Role**: `Concerns concept`

Communities can exist without events.

## RF-004

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-004 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `VP-001` \
  **Role**: `Vision basis`
- **Type**: `Parent` \
  **ID**: `DC-ACTOR` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-EVENT` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-COMMUNITY` \
  **Role**: `Concerns concept`

Users or automated agents can incorporate events.

**Approved bounded clarification:** incorporate a fresh caller-identified event with opaque descriptive text into one existing community, retaining opaque actor identity and kind (user or automated agent). Provenance implies neither ownership nor authorization. Both actor kinds use the same domain transformation; eligibility is external. No social space is required or created. The single-community projection is iteration-local, not a permanent global prohibition on multi-community associations. **Approved v0.3 clarification:** `incorporateEvent` rejects a duplicate event identity or a nonexistent community with a plain `Error`, preserving the entire input state. Identity/description strings remain opaque, including empty strings. Different fresh IDs for the same real-world occurrence are not deduplicated; that policy remains unspecified. No schedule is established by incorporation; RF-010 is a separate operation.

## RF-005

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-005 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DC-USER` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-EVENT` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-EVENT-INTEREST` \
  **Role**: `Concerns concept`

Users may express interest in events independently of other relations. **Human-approved bounded clarification:** event interest and event-specific following are one relation; each user-event pair is unique and repeated interest succeeds unchanged. Add and inspect reject nonexistent events with plain `Error`, preserving the entire input; an absent pair in an existing event returns `false`. Neither subscription, participation nor schedule is required. Opaque identities including empty strings are accepted for existing events. Preserve all unrelated state and input snapshots; otherwise valid snapshots are an explicitly unverified caller obligation. See [OQ-017 approval](../discovery/open-questions.md#oq-017-rf-005rf-017-event-interest-contract).

## RF-006

**Type**: FUNCTIONAL_REQUIREMENT \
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
- **Type**: `Parent` \
  **ID**: `DC-USER` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-SOCIAL-SPACE` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-PARTICIPATION` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-CAPABILITY` \
  **Role**: `Concerns concept`

Users may participate in social spaces and use available contextual capabilities. **Human-approved bounded clarification:** see [OQ-009](../discovery/open-questions.md#oq-009-rf-006-participation-and-capability-use-clarification) and [DD-006](../decisions/006-independent-user-relations.md#social-space-participation-clarification).

## RF-007

**Type**: FUNCTIONAL_REQUIREMENT \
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

Completed events are removed after their scheduled occurrence ends.

**Human-approved bounded clarification:** removal is an explicit caller-invoked operation. An existing scheduled event is eligible when safe-integer `referenceTime >= schedule.end`. Missing/unscheduled events, invalid reference instants, events not yet ended, and events with any associated social spaces reject with plain `Error` and preserve the entire input. Success removes the event and its RF-005/RN-023 event-interest relations while preserving communities, subscriptions, unrelated events, individual history and all other unrelated state. No cascade, timer, system clock or automatic lifecycle management. RF-008 and RF-016 remain separate iterations; OQ-001 remains open for other lifecycle semantics. See [contract and evidence](../specification/events.md#completed-event-removal-contract).

## RF-008

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-008 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DD-005` \
  **Role**: `Decision basis`

Event and social-space relationships are ephemeral and removed with their context.

## RF-009

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-009 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-001` \
  **Role**: `Decision basis`

Subscribers can receive notifications about new or upcoming community events.

## RF-010

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-010 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DC-EVENT` \
  **Role**: `Concerns concept`

Events can be scheduled in the future.

**Human-approved bounded clarification:** separately schedule an existing unscheduled event using required start and end instants and an explicit reference instant, all JavaScript-safe-integer UTC Unix epoch milliseconds. At scheduling time, start is strictly after reference and end strictly after start. These conditions are enforced at the call, not restrictions requiring events to remain in the future as time progresses. Required end times are local to this iteration, not mandatory for all future event types. Preserve event identity, community association, description, original actor provenance, other events, community state and input snapshots. **Approved v0.3 clarification:** reject a nonexistent event, an already scheduled event, any non-safe-integer reference/start/end, start at or before reference, or end at or before start by throwing a simple `Error`. Rejection leaves the entire input state unchanged. `scheduleEvent` guarantees these checks; otherwise valid snapshots and external eligibility remain caller obligations with no implemented/verified production guarantor. Repeated scheduling/rescheduling is rejected, not an update operation. Other invalid-state outcomes, cancellation, lifecycle transitions, timers and automatic deletion remain outside scope. No domain operation reads the system clock.

## RF-011

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-011 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DC-EVENT` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-SOCIAL-SPACE` \
  **Role**: `Concerns concept`

One event can support multiple independent social spaces.

**Human-approved bounded clarification:** social spaces have distinct identities even when sharing the same event and creator. Each retains its own event association and creator provenance. Creating another space preserves all existing modeled state and input snapshots, under the otherwise-valid-state and external-eligibility caller obligations and the now-enforced RF-012 fresh-identity/existing-event checks. Independence of participation, capabilities, ownership and lifecycle remains subject to future functional iterations. No additional operation, full-snapshot validation, authorization, opening or storage behavior is implied. See [DD-002](../decisions/002-social-space.md#bounded-rf-011-clarification).

## RF-012

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-012 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `DC-ACTOR` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-SOCIAL-SPACE` \
  **Role**: `Concerns concept`
- **Type**: `Parent` \
  **ID**: `DC-CREATOR` \
  **Role**: `Concerns concept`

Social spaces can be created automatically or by human actors, with identifiable provenance.

**Human-approved bounded clarification:** create a fresh caller-identified space associated with an existing event and explicit creator provenance, reusing existing actor identity/kind (`user` for humans including organizers; `automated-agent` for automatic/platform actors). Organizer is a role, not a new kind. Space creator provenance is independent of event incorporation provenance and implies neither ownership nor authority. **Approved v0.3 clarification:** `createSocialSpace` rejects a duplicate space identity or nonexistent event with a plain `Error`, preserving the entire input state. Empty/opaque identity strings remain valid. Otherwise valid state, actor kind and external eligibility remain caller obligations. Preserve all prior spaces, complete events and communities; impose no one-space-per-event restriction. Other invalid-input outcomes, authorization, ownership, participation, opening and lifecycle semantics remain outside this iteration. RF-011/RF-013 remain separate. See [OQ-015 approval](../discovery/open-questions.md#oq-015-rf-012-social-space-creation-semantics).

## RF-013

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-013 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-002` \
  **Role**: `Decision basis`

A social space can open before the associated occurrence. **Human-approved bounded clarification:** opening is an explicit operation, not scheduling or automatic activation; it records caller-supplied safe-integer UTC epoch milliseconds as `openedAt` on the existing space. A scheduled associated event is required and `openedAt` must be strictly before its scheduled start. A plain `Error` is thrown for a nonexistent space, unscheduled associated event, already opened space, non-safe-integer opening instant or opening at/after occurrence start; each rejection preserves the entire input state. Success preserves all unrelated state, event data and creator provenance. The strict boundary applies only to this bounded early-opening operation and does not prohibit future opening policies. No clock read, pre-delta, automatic opening, closing, participation, cancellation or rescheduling is introduced.

## RF-014

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-014 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-003` \
  **Role**: `Decision basis`

Compose and suspend capabilities hierarchically. **Approved v0.3 clarification:** both capability inspection and local-selection change reject a nonexistent target node with a plain `Error`, preserving the entire input state. Empty/opaque node identities are not rejected when present. This does not authorize full-hierarchy validation or resolve OQ-005; newly selecting a parent-ineffective capability, root catalog changes and other edit-admissibility decisions retain their existing scope exclusions.

Derived [domain state and operation contracts](../specification/capabilities.md#capability-composition-accepted-dd-003); [specification review and acceptance derivations](../specification/capabilities.md#capability-contract-review) (bounded TypeScript model provisionally approved; OQ-005 remains open).

## RF-015

**Type**: FUNCTIONAL_REQUIREMENT \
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

Nodes can have multiple owners with inherited authority.

**Human-approved bounded clarification:** direct ownership is explicit snapshot data; identity is `(kind, actorId)` reusing existing human/automated actor identity and kind. Effective authority is the union of direct ownership on the existing root-to-target governance path; no upward or sibling propagation. Direct and inherited owners have equal local configuration authority subject to existing capability constraints. An owner-aware capability edit rejects non-owners or missing targets with plain `Error`, preserving the entire input state; the actor-free capability transformation is preserved. Creator provenance never assigns ownership. Nonempty direct-owner sets, otherwise valid hierarchies and capability-edit admissibility remain documented, unverified caller obligations. No owner management, transfer, removal, authentication or application-wide authorization. OQ-005 and remaining OQ-007 questions stay open.

[Contracts](../specification/ownership.md#bounded-ownership-contract), [Gherkin](../specification/ownership.feature), [YAML + CEL](../specification/ownership.yaml), [model](../../implementation/domain/ownership.ts), [acceptance tests](../../implementation/domain/ownership.test.ts).

## RF-016

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-016 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-005` \
  **Role**: `Decision basis`

Preserve individual history summaries independently of removed social contexts.

**Human-approved bounded contract:** persist only a user ID and a nonnegative safe-integer aggregate count of removed Social Spaces in which that user was participating at removal time. Successful RF-008 removal atomically creates/increments one summary per unique current participant before deleting participation. Repeated removal rejects without incrementing again; any rejection (including counter overflow) preserves the entire input. Preserve existing counts except these increments and preserve unrelated summaries. Users who left before removal are not counted; this is not a count of every historical participation. Retain no event/space IDs, participant relationships, conversations, locations or other contextual data in summaries. This explicitly extends RF-008's previous history-preservation behavior. Reputation, ranking, retention periods, storage, privacy-management operations and additional history fields are excluded; OQ-004 remains open for those decisions.

## RF-017

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-017 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-006` \
  **Role**: `Decision basis`

Offer event-specific following independently of participation and subscriptions. The human-approved bounded semantics and exclusions are authoritative in [RF-005](#rf-005) and [OQ-017](../discovery/open-questions.md#oq-017-rf-005rf-017-event-interest-contract).

## RF-018

**Type**: FUNCTIONAL_REQUIREMENT \
**UID**: RF-018 \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DD-007` \
  **Role**: `Decision basis`
- **Type**: `Parent` \
  **ID**: `RN-026` \
  **Role**: `Governing rule`

Support optional restricted access, including invitation or approval mechanisms.

The [human-approved bounded contract](../../verification/reviews/restricted-access-review.md#human-approved-continuation) selects local Social Space open/invitation-only access, explicit snapshot policies (absent means open), owner-managed user invitations, self-acceptance, idempotence and revocation. Owners have no implicit access bypass; eligibility is not participation. Approval requests, expiry, authentication and ancestor policy composition are excluded from this iteration. RN-027 remains Proposed.

[contract](../specification/restricted-access.md#restricted-access-contract), [Gherkin](../specification/restricted-access.feature), [CEL](../specification/restricted-access.yaml), [verification](../specification/restricted-access.md#restricted-access-conformance).

## RF-019

**Type**: FUNCTIONAL_REQUIREMENT \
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

**Type**: SECTION

Capability examples (not mandatory implementations): group chat, real-time participant map, venue floorplan, and live film comments.
