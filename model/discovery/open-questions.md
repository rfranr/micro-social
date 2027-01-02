# Open questions

**Grammar**: @traceability

These are unresolved decisions, not automatically approved requirements.

## OQ-002

**Type**: OPEN_QUESTION \
**UID**: OQ-002

Can events belong to multiple thematic communities? Can events be nested (festival/concert)? Is an event allowed to exist with no social spaces? **RF-004 bounded clarification:** the human approved incorporation into one existing community without requiring or creating a social space for this iteration. This is not a permanent global multi-community restriction or a resolution of broader association/nesting/minimum-space policy. See [RF-004](../requirements/functional.md#rf-004) and [contracts](../specification/events.md#event-incorporation-contracts).

## OQ-003

**Type**: OPEN_QUESTION \
**UID**: OQ-003

Which actors may register events and create spaces under each node? How are organizers identified or verified? **RF-004 bounded clarification:** users and automated agents use the same domain transformation with eligibility external. Retained actor identity/kind is provenance, not ownership or authorization. The broader permission/organizer policy remains open; see [RF-004](../requirements/functional.md#rf-004).

## OQ-004

**Type**: OPEN_QUESTION \
**UID**: OQ-004

What additional persistent individual history fields are allowed, and how should retention protect ephemeral social data and user privacy? Is reputation evaluated, and if so how? **RF-016 bounded clarification approved:** only user ID and aggregate removed-Social-Space count, updated atomically for unique current participants during successful RF-008 removal; safe-integer counters, overflow rejection and entire-input preservation on rejection. This supersedes RF-008's previous history-preservation-only boundary. Users who left are not counted. Contextual data, reputation, ranking, retention periods, storage, privacy-management operations and additional history fields are excluded. See [authoritative contract](../requirements/functional.md#rf-016). The remaining questions stay open.

## OQ-005

**Type**: OPEN_QUESTION \
**UID**: OQ-005

Can unavailable capabilities be selected for the first time? What happens to in-flight operations, existing data, dependencies and reactivation when capabilities are suspended? Capability-contract review also exposes unspecified catalog boundaries: does a root catalog change disable an existing capability or change membership, what identities and initial/default selections are admissible, and what happens to retained selections on permanent removal? See the [bounded contracts and human-review decisions](../specification/capabilities.md#human-decisions-and-implementation-readiness); these are questions, not adopted semantics.

## OQ-007

**Type**: OPEN_QUESTION \
**UID**: OQ-007

What ownership privileges apply beyond local configuration? How are owners added, removed or transferred, and how is the last owner handled? **RF-015 bounded clarification approved:** explicit composite actor ownership, inherited authority and an owner-aware capability edit only; see [approval](../../verification/reviews/hierarchical-ownership-review.md#human-approved-continuation) and [contract](../specification/ownership.md#bounded-ownership-contract). The subsequent [RF-018 approval](../../verification/reviews/restricted-access-review.md) also grants equal direct/inherited invitation-management authority, without owner access bypass. No owner-management or last-owner rule is defined; the remaining questions stay open.

## OQ-010

**Type**: OPEN_QUESTION \
**UID**: OQ-010

Which capabilities, scenarios and testable success criteria define the first indie-music proof of concept?

## OQ-011

**Type**: OPEN_QUESTION \
**UID**: OQ-011

Which DSL or equivalent structured representation best captures the approved relationships, policies and transitions? Where justified, which formal techniques or languages would support verification?

## OQ-012

**Type**: OPEN_QUESTION \
**UID**: OQ-012

**Resolved for this iteration by human clarification:** persistence means community functional lifecycle independent of events. An in-memory domain model is approved; storage, process-restart durability and infrastructure are excluded. No database, repository abstraction or persistence adapter is to be introduced. See the [bounded contracts](../specification/communities.md#persistent-community-contracts) and [review](../specification/communities.md#persistent-community-readiness-review). No other open question is closed.

## OQ-013

**Type**: OPEN_QUESTION \
**UID**: OQ-013

**Resolved by explicit human approval:** subscribing is idempotent; an existing user-community pair succeeds without changing domain state, and each pair has at most one subscription. See [DD-006](../decisions/006-independent-user-relations.md#community-subscription-clarification), [RF-002](../requirements/functional.md#rf-002) and the [subscription review](../specification/subscriptions.md#community-subscription-functional-review). Unsubscribe remains outside this iteration; RN-019 remains Derived.

## OQ-001 — Event and social-space lifecycle

**Type**: OPEN_QUESTION \
**UID**: OQ-001

Can a social space remain active after its occurrence ends? What pre/post deltas, defaults and removal order preserve the event association until the last space closes? How do cancellation/rescheduling affect spaces? **RF-007 bounded clarification approved:** explicit removal of a scheduled event at/after its end rejects while any social space references it; successful removal deletes its event-interest relations and preserves unrelated state. **RF-008 bounded clarification approved:** explicit `removeSocialSpace` removes only a target space's participation, invitations, local access policy, direct ownership and capability node; rejects missing space, missing associated event and descendant hierarchy nodes with plain Error and entire-input preservation; preserves event/interests and unrelated state. Caller readiness and authorization are unverified. No descendant/event cascade. This does not resolve other temporal/lifecycle semantics. See [RF-007](../requirements/functional.md#rf-007), [RF-008](../requirements/functional.md#rf-008) and [RF-008 contract](../specification/social-spaces.md#rf-008-ephemeral-context-removal).

## OQ-006 — Restricted access and visibility

**Type**: OPEN_QUESTION \
**UID**: OQ-006

Confirm visibility/access defaults and inherited semantics, identity of allowed subjects, invitation/approval lifecycle, revocation and owner exceptions. **RF-018 bounded clarification approved:** local open/invitation-only Social Space policies (absent means open), user invitations managed by direct/inherited owners, self-acceptance, idempotence, revocation and no owner access bypass; see [approval and exclusions](../../verification/reviews/restricted-access-review.md). Visibility, broader defaults, approval requests, expiry, ancestor policy composition and remaining questions stay open. RN-027 remains Proposed.

## OQ-008 — Notifications and preferences

**Type**: OPEN_QUESTION \
**UID**: OQ-008

What notifications exist for subscriptions and event interests, including user preferences and event changes?

## OQ-009 — RF-006 participation and capability-use clarification

**Type**: OPEN_QUESTION \
**UID**: OQ-009

What are the exact interaction, joining/leaving, moderation, reporting, consent and location-sharing requirements? **RF-006 bounded clarification approved:** explicit participation, join/leave and contextual capability-use eligibility are specified below; moderation, reporting, consent, location sharing and concrete interaction behavior remain open.

The human approved this bounded contract. `Participation` is an explicit user-Social Space relation with at most one pair per user and space. Joining requires an existing opened space and current access eligibility; repeating an eligible join succeeds unchanged. Leaving requires an existing space, removes the pair, and repeated leave succeeds unchanged. Capability-use eligibility requires participation, current access and the capability in the space's effective contextual capability set. No owner bypass applies. Access is checked at each use; revocation blocks use immediately but does not remove participation. Subscription and event interest remain independent. Invalid operations throw plain `Error` and preserve existing state.

This iteration excludes concrete capability implementations, automatic joining, storage and lifecycle automation. Otherwise valid typed snapshots, readonly callers and correspondence of the Social Space identity to its capability hierarchy target remain caller obligations. The generic guard is not an application-wide authorization or authentication boundary. Moderation, reporting, consent, location sharing and other concrete interactions remain unresolved; OQ-009 is only resolved for the bounded RF-006 contract.

See [RF-006](../requirements/functional.md#rf-006), [DD-006](../decisions/006-independent-user-relations.md#social-space-participation-clarification), and the [domain contract](../specification/social-space-participation.md#social-space-participation-and-contextual-capability-use).

## OQ-014 — RF-010 scheduling semantics

**Type**: OPEN_QUESTION \
**UID**: OQ-014

**Status:** Resolved for this iteration by explicit human approval of the bounded contract and subsequent v0.3 rejection clarification recorded in [RF-010](../requirements/functional.md#rf-010). The initial questions below are historical, not remaining blockers; question 4's identity/temporal precondition-only policy is superseded. See [RF-010](../requirements/functional.md#rf-010) and the [functional review](../specification/scheduling.md#event-scheduling-functional-review).

1. Does a schedule require both occurrence start and end, or only start? Must end be strictly later than start?
2. What time representation, precision and boundary define “future”? May the bounded domain use integer UTC Unix epoch milliseconds and an explicit caller-supplied reference instant, with start strictly greater than that instant (equality is not future), leaving time-zone/date-string conversion outside this slice?
3. May scheduling be a separate transformation on an existing unscheduled RF-004 event, preserving incorporation unchanged? Are rescheduling, repeat scheduling and cancellation outside this iteration, or must any be specified now?
4. May existing identity, valid instants, an admissible future interval and external eligibility be partial-contract preconditions, leaving invalid/missing identity and invalid-time outcomes unspecified rather than inventing validation/error policy?

The original approval required both start/end for this iteration only, JavaScript-safe-integer instants and strict future/order comparisons at scheduling time. **Subsequent v0.3 approval supersedes the precondition-only treatment:** `scheduleEvent` must throw a plain `Error` for a nonexistent event, an already scheduled event, any non-safe-integer reference/start/end, `start <= reference`, or `end <= start`. The operation enforces those checks and preserves the entire input state on rejection. Repeated scheduling/rescheduling is rejected rather than updating an interval; it is no longer an unspecified outcome. Valid calls still preserve event data/provenance, other events, communities and input snapshots, and copy the requested interval. Otherwise valid snapshots and external eligibility remain unverified caller obligations. No full-snapshot validation, scheduling-actor authority, system-clock read, ongoing-future invariant, cancellation, lifecycle transitions, timers or automatic deletion is introduced. Required end times remain local to this slice. OQ-001's social-space timing and deletion questions remain open.

## OQ-015 — RF-012 social-space creation semantics

**Type**: OPEN_QUESTION \
**UID**: OQ-015

**Status:** Resolved for this iteration by explicit human approval of all three points below. These questions are historical; see the [existing functional review and approved continuation](../specification/social-spaces.md#social-space-creation-functional-review).

1. May the bounded creation data be only a fresh caller-supplied space identity, an existing event identity and creator provenance, with no name/description or other required fields?
2. May existing `EventProvenance` be reused unchanged: human creators (including organizers) use `kind: 'user'`, and automatic/platform creation uses `kind: 'automated-agent'` with an identifiable caller-supplied actor ID? This would not introduce an organizer role, a platform actor kind or automatic triggering policy.
3. May valid state, fresh space identity, existing event and external eligibility be partial-contract preconditions, leaving invalid-input/repeated-identity outcomes unspecified? No schedule prerequisite or timing behavior is proposed; creation is not opening/activation.

The human approved a separate pure create transformation preserving existing spaces, complete event/community data and input snapshots, without a one-space-per-event restriction. Creator provenance is independent of event incorporation provenance and implies neither ownership nor authority. Organizer is a role, not a new actor kind; this slice records human organizers as `user` without modeling roles. The original fresh-identity/existing-event preconditions are **superseded by the subsequent RF-012 v0.3 approval**: duplicate space identity or nonexistent event throws a plain `Error`, preserving the entire input state. Otherwise valid state, actor kind and external eligibility remain unverified caller obligations. Other invalid-input outcomes, authorization, ownership, participation, opening and lifecycle semantics remain outside this iteration. RF-011 and RF-013 remain separate iterations. OQ-003 permission/organizer questions and OQ-001 temporal/lifecycle questions remain open.

## OQ-016 — RF-011 meaning of independent social spaces

**Type**: OPEN_QUESTION \
**UID**: OQ-016

**Status:** Resolved for this iteration by explicit human approval of the bounded definition below. The initial question is historical; see the [existing assessment and conformance evidence](../specification/social-spaces.md#independent-social-spaces-assessment).

May this iteration define sufficient independence as **distinct space identities on the same event, each retaining its own event reference and explicit creator provenance, with creation of another space preserving every prior space, event, community and input snapshot**? Different spaces may have equal or different creator identity/kind; sharing an event or creator must not merge them. This is independence of the existing bounded records under creation, not independent behavior for operations that do not exist.

The human approved distinct space identities even when event and creator are shared, per-space retention of event association and creator provenance, and preservation of all existing state during creation. Reuse `SocialSpaceSnapshot`, `createSocialSpace` and the existing CEL `create` contract with extended Gherkin, executable acceptance coverage and RF-011/RN-006 traceability. Independence of participation, capabilities, ownership and lifecycle remains subject to future functional iterations. No authorization, opening, storage, concurrency or arbitrary-caller-mutation behavior is added. Readonly callers remain responsible for not directly mutating snapshots. Subsequent RF-012 v0.3 identity rejection applies to the reused operation; otherwise valid snapshots and eligibility remain unverified caller obligations. Other open questions are not resolved.

## OQ-017 — RF-005/RF-017 event-interest contract

**Type**: OPEN_QUESTION \
**UID**: OQ-017

**Status:** Resolved for this iteration by explicit human approval of the bounded contract below, in full. Review baseline: beyond-codegen-framework v0.3, commit `f79f253b8f1804ff051c8698409542d38dc01ec0`.

[DD-006](../decisions/006-independent-user-relations.md), [RF-005](../requirements/functional.md#rf-005), [RF-017](../requirements/functional.md#rf-017) and [RN-020–022](../requirements/business-rules.md#rn-020) establish independent event following, but do not define repeated requests, pair uniqueness or missing-event outcomes. OQ-013 approves idempotence only for community subscriptions; it is not approval for event interest.

Human-approved bounded contract:

1. Treat expressing interest and event-specific following as one relation, not two relations or operations. Provide a pure add-interest transformation and read-only pair inspection, reusing existing `Event`, `EventId` and `UserId` conventions. Do not require a schedule, social space, community subscription or participation.
2. Each user-event pair has at most one interest. Explicitly approve idempotence: repeating an existing pair succeeds with unchanged domain state. Distinct users may follow the same event, and one user may follow multiple events.
3. Both add and inspection throw a plain `Error` for a nonexistent event, preserving the entire input state. Inspection of an absent pair on an existing event returns `false`. Opaque identities, including empty strings, are accepted when the event exists; no user lookup is introduced.
4. Successful addition creates only the requested pair and preserves all previous interests, complete event/community/social-space/subscription data and input snapshots. Inspection is read-only; rejected calls preserve all input state. Participation remains unimplemented; do not claim verified participation behavior.
5. The domain operations guarantee event existence checks and pair uniqueness preservation from otherwise valid snapshots. Callers remain responsible for otherwise valid snapshots (including existing interest references and unique pairs), readonly use and external eligibility; there is no implemented or verified production guarantor for these obligations. Do not add full-snapshot validation or claim invalid snapshots are rejected.
6. Exclude unfollow/removal, notifications (OQ-008/RF-019), participation (OQ-009), event deletion and cleanup (RN-023/OQ-001), authentication, authorization and storage. Temporary following does not imply an implemented expiry mechanism.

Derive Gherkin, YAML + CEL, TypeScript and executable acceptance checks for new/duplicate/absent pairs, multiple users/events, scheduled and unscheduled events, opaque/empty identities, actual missing-event rejection, independence and complete state preservation. Reuse existing verification tooling; update authoritative Implementation metadata only from actual conformance evidence. This approval establishes functional intent, not implementation evidence.

Do not silently close questions while modeling, specifying, testing or implementing behavior. Record decisions and trace them to their human approval. Questions may remain open across iterations; identify which unresolved decisions affect the functional scope being implemented and resolve material ambiguities for that scope. No question is closed by this guidance.
