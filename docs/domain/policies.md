# Hierarchical policies

## Capability composition — accepted (DD-003)

Let C(n) denote configured capabilities and E(n) effective capabilities. At the root, E(root) is the configured root catalog. For a non-root node:

```text
E(n) = C(n) ∩ E(parent(n))
```

Thus effective capabilities always form subsets of their ancestors' effective capabilities. A descendant cannot override an ancestor's restriction.

The Suspend strategy is accepted: local selections survive an ancestor disabling a capability, but it becomes ineffective until ancestor availability returns. Restoration still requires selection at **every** intervening node. A locally unselected capability does not become effective merely because an ancestor restores it.

The following state and contracts are derived; the corresponding bounded TypeScript model is **provisionally approved** for implementation. This does not approve any additional functional semantics. Sources: [RF-014](../../requirements/functional.md#rf-014), [RN-009–012](../../requirements/business-rules.md#rn-009), [DD-003](../../decisions/003-capability-composition.md), [Gherkin](../../specification/capabilities.feature) and [CEL](../../specification/capabilities.yaml). Acceptance derivations and consistency findings are in the [specification workspace](../../specification/README.md#capability-contract-review).

### Minimal domain state

[TypeScript domain model](../../domain/capabilities.ts).

Capability identities are abstract; chat and map are examples, not a required catalog. Order and duplicates carry no meaning. No separate suspended flag, historical selection, restoration queue or capability instance is needed: the suspended subset is `C(n) - E(n)`. Neither `local_before` in CEL nor the before-state below is persistent domain state; each is a comparison value for a transition.

The hierarchy is an input assumption, not a hierarchy-creation contract. This slice does not settle multi-community Events or nested Events (OQ-002), catalog membership/lifecycle (RN-008 is Derived), or initialization/default selections. It does not imply that configured sets must be subsets of their parent's **current effective** set: that would contradict Suspend.

### Invariants

For every valid snapshot (RF-014, RN-009, RN-012, DD-003):

- `E(root) = C(root)`; every other `E(n) = C(n) ∩ E(parent(n))`.
- Consequently `E(n)` is a subset of `C(n)` and of every ancestor's effective set.
- Equivalently, `E(n)` is the intersection of all configured sets on the root-to-`n` path, including `n`.
- Suspension does not itself mutate any local selection. Availability returning does not override another local or ancestral omission.

Configuration preservation is a **transition** invariant for nodes not being edited, not a prohibition on intentional local edits (RN-010). An effective capability is available under capability composition only; it is not a grant of access, participation or ownership.

### Operation contracts

These are domain transformations on valid snapshots, not APIs. All contracts assume the fixed finite single-parent hierarchy above and use set semantics. They describe capability composition only: caller authority and lifecycle eligibility are external preconditions, not decided here. Both operations enforce target existence: a nonexistent target node throws a plain `Error`, preserving the entire input state. Empty/opaque node identities are valid when present. Hierarchy validity (finite, acyclic, one root, existing parents/configured sets), authority/lifecycle eligibility and otherwise admissible edits remain caller obligations with no implemented/verified production guarantor. No full-hierarchy validation or additional rejection policy is approved; other invalid-input and concurrency outcomes remain unspecified. The two bounded operations are implemented in the linked TypeScript model; no broader application behavior is introduced.

#### Inspect capability composition

- **Inputs:** an otherwise valid snapshot and node `n`; nonexistent target rejection is enforced.
- **Preconditions:** every node on its root path has a configured set.
- **Output:** its configured and effective sets `(C(n), E(n))`; the suspended subset can be derived if needed.
- **Postconditions:** the returned effective set satisfies the invariants; no state changes.
- **Trace:** RF-014, RN-009, DD-003; CEL's intersection clauses. This supplies the observations used by SC-004/SC-005 and both Gherkin scenarios.

#### Change a local capability selection

- **Inputs:** an otherwise valid before-snapshot, target node `t` (nonexistent target rejection is enforced), and the requested replacement set `S`. Replacement is a specification notation for the resulting local choice, not a chosen interaction design.
- **Preconditions:** the hierarchy stays fixed; the change is otherwise permitted by the domain. For a non-root node, requests that newly select a capability currently ineffective at its parent are **outside this contract pending OQ-005**. Keeping an already-selected suspended capability is not a new selection. Root catalog membership changes and selection defaults also remain outside the reviewed contract pending clarification.
- **Output:** an after-snapshot, exposing the resulting configured and effective sets. The before-snapshot is only a specification input for comparison.
- **Postconditions:** `C_after(t) = S`; for all `n != t`, `C_after(n) = C_before(n)`. Re-derive all effective sets using the after-state equations. The target and descendants therefore obey every ancestor restriction without losing their own configuration. Effective sets outside the target subtree are unchanged. The hierarchy is unchanged; effects on unmodeled runtime state are not specified here (OQ-005).
- **Suspension case:** omitting a previously selected capability from `S` makes it ineffective at `t` and every descendant, preserving every descendant's selection (SC-004).
- **Restoration case:** adding it back makes it effective at exactly those nodes whose whole root path selects it (SC-005). No separate restore operation or automatic descendant reconfiguration is needed.
- **Trace:** RF-014, RN-009–012, DD-003; both Gherkin scenarios. CEL applies to each unchanged **non-root descendant**, using its actual after-state parent effective set. Its preservation clauses must **not** be applied to the edited target when its configuration changes.

The transformation defines the outcome of an admissible edit, not a total decision procedure for accepting any request. Whether owners may initially select unavailable capabilities, and what happens to ongoing use or existing data, remain [OQ-005](../../discovery/open-questions.md). Those decisions must not be inferred from these equations. Root evaluation is covered; changing the root catalog is not thereby approved.

## Persistent community contracts

Sources: [RF-001](../../requirements/functional.md#rf-001), [RF-003](../../requirements/functional.md#rf-003), [DD-001](../../decisions/001-event-centric-social.md). [TypeScript model](../../domain/communities.ts), [Gherkin](../../specification/communities.feature), [CEL](../../specification/communities.yaml) and [review/evidence](../../specification/README.md#persistent-community-readiness-review).

The human clarification approves an **in-memory domain model**: persistence means community lifecycle independent of events, not technical storage durability. No database, repository abstraction or adapter is introduced.

### State and invariants

A community snapshot maps a caller-supplied identity to opaque thematic information (`theme`). Neither community existence nor inspection requires event references or a positive event count. Event contexts are not owned by this model; changing an external event context does not edit the community snapshot. This is not a new event-removal operation or deletion-order policy.

This bounded thematic projection does not model the full governance node: ownership, capabilities and access remain separate contracts. Identity allocation, naming/validation rules, authorization, ownership initialization, updates/deletion and other invalid-input outcomes are not specified here. The approved v0.3 identity checks below are enforced by the operations, not delegated to callers. Otherwise valid snapshots and creation eligibility remain caller obligations with no implemented/verified production guarantor. Readonly types express the caller's obligation not to mutate a snapshot directly; they are not runtime freezing or storage guarantees.

### Operations

- **Create:** given a valid snapshot, a fresh identity and thematic information for an otherwise admissible creation, return a snapshot with exactly that new community. Preserve every existing identity/theme and leave the input unchanged. The caller establishes eligibility outside this partial contract. No event is required or created; no subscriptions, social interaction or notifications are implied.
- **Inspect:** given a valid snapshot and existing identity, return its thematic information, leaving the snapshot unchanged. Repeated inspection returns the same information absent a community edit, irrespective of external event context.

Map keys provide unique identities. `createCommunity` throws a plain `Error` for a duplicate identity; `inspectCommunity` throws a plain `Error` for a nonexistent identity. Each rejection preserves the entire input state. Identity/theme strings remain opaque, including empty strings. The operations guarantee these identity checks; no full-snapshot validation is implied. No theme uniqueness, normalization, default, generated identity or community expiration rule is introduced. These contracts do not resolve OQ-001–OQ-008 or implement event associations/lifecycles.

## Community subscription contracts

Sources: [RF-002](../../requirements/functional.md#rf-002), [RN-003](../../requirements/business-rules.md#rn-003), [RN-016](../../requirements/business-rules.md#rn-016), [RN-022](../../requirements/business-rules.md#rn-022), [DD-006](../../decisions/006-independent-user-relations.md#community-subscription-clarification). [TypeScript model](../../domain/subscriptions.ts), [Gherkin](../../specification/subscriptions.feature), [CEL](../../specification/subscriptions.yaml), [acceptance tests](../../domain/subscriptions.test.ts), [review/evidence](../../specification/README.md#community-subscription-functional-review).

The explicitly approved clarification makes subscription idempotent and each user-community pair unique. Use an in-memory projection containing the **existing `CommunitySnapshot`** and a collection of `{userId, communityId}` pairs with set semantics. User identities are opaque caller-supplied strings, not managed users. No separate subscription identity, timestamp, status, event reference or participant record is needed. Community themes do not determine subscription identity.

### State and operation contracts

Valid snapshots contain at most one subscription per pair, each referring to an existing community. Readonly types express an input obligation, not runtime freezing. Both operations guarantee requested-community existence checks: a nonexistent community throws a plain `Error` and preserves the entire input state. Valid snapshots (including unique pairs and valid existing references) and eligibility remain external caller obligations without an implemented/verified production guarantor. Other invalid-input outcomes, authorization and concurrent changes remain unspecified. User/community identities remain opaque, including empty strings; no user registry or general validation is introduced.

- **Subscribe:** given a valid before-snapshot, user identity and existing community identity for an otherwise admissible request, return a snapshot whose subscriptions equal the previous set union that pair. Preserve every community and every other pair; leave the input unchanged. If already present, succeed with no domain-state change and no duplicate. Success is normal return, not a new API response/error convention. Object allocation/identity is not prescribed.
- **Inspect:** given a valid snapshot, user identity and existing community identity, return whether that pair is present. Both present and absent results are specified; no domain state changes. No user registration is required or inferred.

Many users may subscribe to one community and a user may subscribe to many communities independently. No event or participation precondition is added. Neither operation creates participation, event interest, interaction authority or notifications. Their absence in this bounded projection does not constitute application-level enforcement of RN-003 or implementations of event/participation operations. No unsubscribe, account management, authentication, access policy, storage, restart durability or infrastructure is introduced. RN-019 remains Derived; OQ-006/OQ-008 remain unresolved outside this slice.

## Event incorporation contracts

Source: [RF-004 and its explicitly human-approved bounded clarification](../../requirements/functional.md#rf-004). [TypeScript model](../../domain/events.ts), [Gherkin](../../specification/events.feature), [CEL](../../specification/events.yaml), [acceptance tests](../../domain/events.test.ts) and [review/evidence](../../specification/README.md#event-incorporation-functional-review).

### State and preconditions

An in-memory event snapshot contains the existing `CommunitySnapshot` and a map from opaque caller-supplied event identity to `{communityId, description, provenance: {actorId, kind}}`. Description and actor identity are opaque strings. Actor kind is `user` or `automated-agent`; this is provenance only, not ownership, authorization or an actor registry. No user/agent class hierarchy is needed.

Valid snapshots have unique event identities and existing community references. Incorporation itself guarantees fresh event identity and target-community existence by rejecting duplicate event identities or nonexistent communities with a plain `Error`, preserving the entire input state. Otherwise valid snapshots, the actor-kind domain and eligibility remain caller obligations with no implemented/verified production guarantor. Eligibility is external, using the same transformation for both actor kinds. Readonly types express callers' obligation not to mutate state; runtime freezing is not promised. Other validation/invalid-input outcomes, real-world duplicate-occurrence detection and concurrency remain unspecified. Empty/opaque identity and description strings are not rejected. Reusing an event identity is rejected regardless of whether its old data matches the request.

### Incorporate

Given a valid before-snapshot, fresh event ID, existing community ID, opaque description and actor provenance, return a snapshot containing exactly the requested new event. Preserve every existing event (including description, community reference and provenance), all community identities/themes and the input snapshot. Only the requested event is added. Direct reading of the event map observes its data; no separate discovery/query feature is introduced.

One existing community is referenced per event in this iteration's projection, not a permanent global multi-community restriction. No social space is required or created; this bounded human approval does not resolve broader OQ-002 association/nesting/minimum-space policy. No ownership or authorization is established by provenance. Incorporation establishes no schedule, clock, lifecycle/deletion, notifications, subscriptions, event interest, participation, storage, authentication, actor management or external integration. Existing events' optional schedules are preserved as part of their data. RF-010 adds the separate operation below; OQ-003's broader permission policy remains open.

## Event scheduling contract

Source: [RF-010 and human approval](../../requirements/functional.md#rf-010), [OQ-014](../../discovery/open-questions.md#oq-014--rf-010-scheduling-semantics). [Model/implementation](../../domain/events.ts), [Gherkin](../../specification/scheduling.feature), [CEL](../../specification/scheduling.yaml), [acceptance tests](../../domain/scheduling.test.ts), [review/evidence](../../specification/README.md#event-scheduling-functional-review).

Extend the existing `IncorporatedEvent` with an optional `schedule: {start, end}`. Incorporation remains unchanged and creates an unscheduled event. Scheduling assumes otherwise valid state and an externally eligible request; these remain unverified external caller obligations. The scheduling operation itself guarantees the target-existence, unscheduled-state and temporal checks below. Start, end and explicit reference are integer UTC Unix epoch milliseconds representable as JavaScript safe integers (inclusive range ±9007199254740991). Require `start > reference` and `end > start` at the call. Required end times are specific to this slice, not all future event types. Before-state validity does not require existing schedules to remain in the future relative to a later reference.

`scheduleEvent(before, id, schedule, reference)` returns a snapshot adding exactly the requested start/end schedule to the target. Preserve its identity, community association, description and original actor provenance, all other events (including schedules), all community data and the input snapshot. Scheduling does not confer authority, record a replacement actor or create a social space. Readonly callers must not mutate snapshots; runtime freezing is not promised. Copy the supplied interval so later changes to the request cannot alter the returned schedule.

The human-approved RF-010 v0.3 clarification requires `scheduleEvent` to throw a simple `Error` for a nonexistent target, an already scheduled target, any non-safe-integer reference/start/end (including fractions, NaN and infinities), `start <= reference`, or `end <= start`. Perform these checks before any state change. Every rejection preserves the entire input snapshot, including all events, existing schedules, provenance and communities; the request interval also remains unchanged. No custom error hierarchy or error precedence is introduced. Repeated scheduling/rescheduling is rejected rather than updating the schedule. Other malformed-state/input policies, cancellation and concurrency remain unspecified; no production caller guarantee for otherwise valid snapshots or eligibility is implemented or verified. No system-clock read, ongoing future invariant, lifecycle transition, timer, job, automatic deletion, notification, storage or infrastructure is introduced. Time-zone/string conversion and broader OQ-001 lifecycle semantics remain outside scope. Merely advancing the reference used for a later operation does not mutate an earlier schedule.

## Social-space creation contract

Source: [RF-012](../../requirements/functional.md#rf-012), [RN-004/RN-005/RN-007](../../requirements/business-rules.md#rn-004), [DD-002](../../decisions/002-social-space.md#bounded-rf-012-clarification) and human approval of [OQ-015](../../discovery/open-questions.md#oq-015--rf-012-social-space-creation-semantics). [Model](../../domain/social-spaces.ts), [Gherkin](../../specification/social-spaces.feature), [CEL](../../specification/social-spaces.yaml), [acceptance tests](../../domain/social-spaces.test.ts), [review/evidence](../../specification/README.md#social-space-creation-functional-review).

`SocialSpaceSnapshot` extends the existing `EventSnapshot` with a map from opaque `SocialSpaceId` to `{eventId, provenance: EventProvenance}`. Every space references an existing event and records an explicit actor identity/kind. Human creators (including organizers) use `user`; automatic/platform actors use `automated-agent`. Organizer is a role, not a new kind; no role model is introduced. Space creator provenance is independent of the event's incorporation provenance, with no ownership or authority implied.

`createSocialSpace(before, id, eventId, provenance)` itself guarantees fresh space identity and event existence: duplicate space identity or nonexistent event throws a plain `Error`, preserving the entire input state. Empty/opaque identity strings remain valid. Otherwise valid state, actor-kind domain and external eligibility remain caller obligations with no implemented/verified production guarantor. It returns a snapshot adding exactly the requested space. Preserve complete prior spaces, events (including optional schedules and original actor provenance), communities and input snapshots. Copy requested provenance so later request edits cannot change the result. Maps are keyed by space identity, not event identity; there is no one-space-per-event restriction. [RF-011](../../requirements/functional.md#rf-011) and the human-approved [OQ-016](../../discovery/open-questions.md#oq-016--rf-011-meaning-of-independent-social-spaces) reuse this exact contract: distinct space IDs remain distinct even with equal event references and equal complete creator provenance. Each retains its own association/provenance; creation preserves all prior modeled state. The existing CEL `create` exact-addition and frame clauses already express this bounded independence; no second constraint or operation is needed. See [RF-011 acceptance derivation/evidence](../../specification/README.md#independent-social-spaces-assessment). Independence of participation, capabilities, ownership and lifecycle remains subject to future iterations.

This remains a partial contract: only the specified identity checks are enforced, not arbitrary snapshot validation. Other malformed/missing inputs and concurrency outcomes remain unspecified. Readonly callers must not mutate snapshots; runtime freezing is not promised. Creation has no schedule prerequisite and is not opening/activation. RF-013 is a separate explicit operation defined below. No automatic trigger, closing, participation, ownership, authorization, runtime capabilities or storage is implied. OQ-001 remains open for other lifecycle semantics; OQ-003 remains open for broader permission policy.

## Social-space opening contract

Source: [RF-013 and human-approved bounded clarification](../../requirements/functional.md#rf-013), [DD-002](../../decisions/002-social-space.md), and [OQ-001](../../discovery/open-questions.md#oq-001). Reuses the existing `SocialSpaceSnapshot`, `EventSnapshot`, `EventSchedule` and `SocialSpace` models. See [domain operation](../../domain/social-spaces.ts), [Gherkin/CEL](../../specification/social-spaces.feature), [acceptance tests](../../domain/social-spaces.test.ts), and [evidence](../../specification/README.md#rf-013-early-opening-evidence).

`SocialSpace` has an optional `openedAt` field. `openSocialSpace(before, id, openedAt)` is an explicit pure domain operation, separate from event scheduling. `openedAt` is caller-supplied UTC Unix epoch milliseconds and must be a JavaScript safe integer. The target space must exist and must not already have `openedAt`; its associated event must have an `EventSchedule`; and `openedAt < event.schedule.start` is required. The strict boundary is specific to this approved early-opening operation, not a universal opening policy for future iterations.

The operation throws a plain `Error` for a nonexistent space, missing associated event schedule, already opened target, non-safe-integer `openedAt`, or `openedAt` at/after occurrence start. Checks happen before state changes; every rejection preserves the whole input snapshot. Success returns a snapshot changing only the target space's `openedAt`, preserving its event association and creator provenance, all other spaces, complete events and communities, and input snapshot. The value is supplied by the caller; no system clock is read. Otherwise valid snapshots remain caller obligations; no full-snapshot validation is added.

This operation does not schedule an event or automatically activate a space. No pre-delta configuration, automatic opening, closing, participation, cancellation or rescheduling is introduced. OQ-001 remains open for remaining lifecycle semantics, including post-occurrence lifetime, deletion ordering and effects of cancellation/rescheduling. No other opening policy is constrained by this bounded contract.

## Ownership — accepted (DD-004)

Let O(n) be direct owners and A(n) effective authority.

```text
A(root) = O(root)
A(n) = O(n) ∪ A(parent(n))
```

Effective owners have equivalent authority over local configuration. Authority follows descendants, not ancestors or sibling nodes. A superior owner can impose a restriction on a superior node rather than relying on local precedence. Creation, ownership and reputation are separate.

Privileges beyond the bounded local capability edit, transfers, delegation and dispute resolution remain open.

### Bounded ownership contract

Human-approved [RF-015](../../requirements/functional.md#rf-015), [RN-013–015](../../requirements/business-rules.md#rn-013), [RN-024](../../requirements/business-rules.md#rn-024) and [DD-004](../../decisions/004-contextual-ownership.md); [approval record](../hierarchical-ownership-review.md#human-approved-continuation). [Model](../../domain/ownership.ts), [Gherkin](../../specification/ownership.feature), [YAML + CEL](../../specification/ownership.yaml), [acceptance tests](../../domain/ownership.test.ts), [evidence](../../specification/README.md#ownership-implementation-and-conformance-evidence).

**State:** reuse `CapabilitySnapshot` as `hierarchy`, with the existing `NodeId`, parent links and configured sets; `directOwners` maps those same node IDs to explicitly supplied owner collections. Do not duplicate parent links or derive them from community/event/space projections. `Owner` reuses `EventProvenance` identity/kind structurally: identity is exactly `(kind, actorId)`. Human and automated actors can own nodes; equal IDs across kinds are distinct. Collections have set semantics by that pair, not object identity or concatenated strings. Duplicate representations of the same pair add no authority. No owner record is inferred from provenance, subscriptions or participation.

**Caller obligations:** otherwise valid finite single-parent hierarchy (one root when nonempty, existing parents, acyclicity and configured sets), explicit nonempty direct-owner collections for every node, valid actor kinds, readonly snapshot use and existing capability-edit admissibility. These are unverified obligations with no implemented or verified production guarantor. No full-snapshot validation or behavior for ownerless/malformed snapshots is claimed. Empty hierarchy inspection/edit is a missing-target case. Identity strings remain opaque, including empty strings. No owner registry or new actor-kind model.

**Operations and enforced guarantees:**

- `inspectOwnership(snapshot, node)` returns direct owners `O(node)` and effective owners `A(node)`, with composite set semantics and no snapshot mutation. `hasLocalConfigurationAuthority(snapshot, node, actor)` returns exact membership in `A(node)`, including `false` for absent actors on existing nodes. Both throw plain `Error` for a nonexistent node, preserving all input state. Root authority is only its own direct set. No upward/sibling authority is included.
- `changeOwnedLocalCapabilitySelection(before, node, actor, selection)` checks requested-node existence and effective ownership, throwing plain `Error` for a missing node or non-owner before any changes. On success it reuses `changeLocalCapabilitySelection` with the same admissibility obligations; only the target's configured set changes to a copy of the selection. Direct/inherited owners have identical authority, with no precedence. Preserve hierarchy shape, all other configurations, all ownership, creator provenance, supplied unrelated snapshot fields, all input snapshots and the request. Rejection preserves the entire input state and request. Inspection is read-only. Runtime freezing and arbitrary caller mutation are not promised.
- Effective capabilities still use the existing intersection along the ancestor path; ownership never bypasses an ancestor restriction. Root catalog edits and newly selecting unavailable capabilities retain OQ-005 exclusions. The actor-free lower-level transformation stays unchanged and is not an ownership-enforcing boundary. Only the new operation enforces ownership; no authentication or application-wide authorization is claimed.

The RF-015 slice introduces no initialization, assignment/addition, removal, transfer, last-owner, ownership-management permissions, hierarchy mutation, concurrency, storage, access policy, RBAC or other privilege. The subsequent [RF-018 contract](#restricted-access-contract) separately approves owner-managed invitations, reusing this authority without changing ownership operations. Existing creation operations remain unchanged and establish no ownership. OQ-005 and remaining OQ-007 questions stay open.

## Visibility and access — accepted feature direction (DD-007)

Visibility and access are independent, optional policy dimensions.

Candidate visibility: Public / Restricted.
Candidate access: Open / Approval / Invitation.
Candidate default: open/public.

Candidate composition: effective visibility is the intersection of ancestor and local visibility grants; effective access is the conjunction of applicable conditions. Descendants must not bypass ancestor restrictions. This precise composition, defaults, subject sets and owner bypass behavior require confirmation; the user approved optional restricted spaces and invitation/approval support, not all these details.

The subsequent [RF-018 bounded approval](../restricted-access-review.md#human-approved-continuation) selects only the local access contract below. The other candidates above remain unapproved; RN-027 remains Proposed.

## Restricted-access contract

[RF-018](../../requirements/functional.md#rf-018), [RN-026](../../requirements/business-rules.md#rn-026), [DD-007](../../decisions/007-optional-access-policies.md) → [Gherkin](../../specification/restricted-access.feature), [CEL](../../specification/restricted-access.yaml), [TypeScript](../../domain/restricted-access.ts), [acceptance tests](../../domain/restricted-access.test.ts).

Policies are explicitly supplied local Social Space snapshot data: `open` or `invitation-only`; absence means open. `inspectAccessEligibility` returns true for open/absent policies or an accepted user invitation, otherwise false. Ownership never bypasses this test. Eligibility neither creates nor implies participation. No ancestor policy is consulted.

`issueInvitation` and `revokeInvitation` reuse effective ownership authority (composite actor kind/ID, direct and inherited equal). Issuance adds pending status only if absent, preserving accepted status on repeat. Revocation removes pending or accepted entries, and absent-entry revocation succeeds unchanged. `acceptInvitation` takes the accepting user actor, not a separate target: only that user's existing invitation may become accepted. Repeated acceptance succeeds unchanged. Automated actors may manage invitations as owners but cannot accept user invitations. Invitations may be managed for open as well as restricted spaces; only the local policy affects eligibility.

All operations reject missing spaces with plain `Error`; management rejects non-owners, and acceptance rejects automated actors or absent invitations with plain `Error`. No rejection mutates input. Successful transformations preserve complete inputs and all unrelated snapshot data; read-only inspection preserves everything. Pair uniqueness is structural in nested maps. Empty string IDs remain opaque valid IDs, consistent with existing identity types.

Callers supply typed, otherwise-valid snapshots, with existing space IDs mapped into the valid ownership hierarchy, valid explicit owner sets/policy/status values and readonly use. Authentication, runtime decoding and validation of arbitrary malformed snapshots are not provided; these inherited boundary assumptions are unverified, not claims of invalid-state rejection. See [review and coverage derivation](../restricted-access-review.md). Policy configuration, approval requests, expiry and ancestor composition are excluded; remaining OQ-006 questions remain open.


## Social-space participation and contextual capability use

Human-approved [RF-006](../../requirements/functional.md#rf-006) and bounded [OQ-009 clarification](../../discovery/open-questions.md#oq-009--rf-006-participation-and-capability-use-clarification), traced to DD-002/DD-003/DD-006/DD-007 and RN-016/RN-017/RN-018/RN-022. See [model and operations](../../domain/social-space-participation.ts), [Gherkin](../../specification/social-space-participation.feature), [YAML + CEL](../../specification/social-space-participation.yaml), [acceptance tests](../../domain/social-space-participation.test.ts) and [conformance evidence/limits](../../specification/README.md#rf-006-participation-conformance).

`ParticipationSnapshot` extends the existing local access/ownership/social-space snapshot and adds `participation: Map<SocialSpaceId, Set<UserId>>`. The nested set represents unique user-space pairs. The Space ID is also the contextual capability hierarchy target; callers supply otherwise valid snapshots where this correspondence holds. No user registry or new identity type is introduced.

`joinSocialSpace(before, space, user)` requires an existing space whose `openedAt` is set and current `inspectAccessEligibility` to be true. It throws plain `Error` for a missing, unopened or currently inaccessible space, with the entire input unchanged. An eligible existing pair succeeds with the original snapshot unchanged; otherwise exactly that pair is added. No owner bypass is applied. Opened means the existing explicit RF-013 state; this operation does not inspect a clock or add lifecycle rules.

`leaveSocialSpace(before, space, user)` requires an existing space, throws plain `Error` for a missing space without mutation, and removes only the requested pair. An absent pair is a successful unchanged no-op. Leave does not require the space to remain open or access to remain eligible. Empty per-space participant sets are removed from the map.

`assertContextualCapabilityUse(snapshot, space, user, capability)` is a generic guard, not a concrete capability implementation. It succeeds only if the space exists, the user currently participates, current local access eligibility is true and the capability belongs to `inspectCapabilityComposition(snapshot.hierarchy, space).effective`. A failed condition throws plain `Error` without state change. It rechecks current access on every call: revocation immediately blocks subsequent use while leaving the participation pair intact. Ownership never bypasses participation, access or effective capability restrictions. Concrete capability effects remain outside this model.

All successful changes preserve unrelated fields, complete snapshot data and input snapshots. Subscription and event-interest state is neither required nor changed; joining does not create either relation. Leave does not remove either. Callers remain responsible for otherwise valid snapshots, readonly use, valid identities/status data, and the space-to-hierarchy target correspondence; arbitrary malformed-state validation, authentication and application-wide authorization are not provided. This is bounded in-memory behavior only; automatic joining, storage, lifecycle automation and concrete capability behavior are excluded. Moderation, reporting, consent, location sharing and broader concrete interaction requirements remain open under OQ-009.

## Event-interest contract

**Approved:** [OQ-017](../../discovery/open-questions.md#oq-017--rf-005rf-017-event-interest-contract), realizing [RF-005](../../requirements/functional.md#rf-005), [RF-017](../../requirements/functional.md#rf-017), RN-020/RN-021 and the bounded RN-022/DD-006 independence.

Event interest and event-specific following are one relation `{userId, eventId}`, with no separate identity. Reuse `UserId` and the existing event snapshot/identity; no new user model. `expressEventInterest` adds exactly one absent pair, or succeeds unchanged for an existing pair. Pair uniqueness and idempotence are explicitly human-approved for this relation, not inferred from subscriptions. `inspectEventInterest` returns pair membership, including `false` for an absent pair in an existing event. Both operations throw a plain `Error` for a nonexistent event before changing state.

The operations guarantee existing-target checks, unique-pair preservation from valid state, exact addition, read-only inspection, complete input preservation and unchanged unrelated fields (including supplied subscriptions and spaces). No subscription, participation, schedule or space is required; scheduled events are equally eligible. Opaque strings including empty identities have no additional validation. There are no clocks or time-dependent restrictions.

Callers guarantee otherwise valid snapshots (unique interest pairs referring to existing events and otherwise valid event/community data), readonly use and external eligibility. No production boundary establishes or verifies these obligations; malformed snapshots are not validated and their outcomes are not specified. This is a bounded in-memory contract, not full invalid-state handling. Participation operations remain absent, so their independence cannot be verified. Existing domain operations use bounded projections, not a new aggregate or orchestration layer.

[Model and implementation](../../domain/event-interest.ts), [Gherkin](../../specification/event-interest.feature), [YAML + CEL](../../specification/event-interest.yaml), [acceptance tests](../../domain/event-interest.test.ts), and [conformance evidence/limits](../../specification/README.md#event-interest-implementation-and-conformance-evidence) form the navigable trace. Removing interest, notifications, event-deletion effects, participation, authentication, authorization and storage remain excluded; OQ-001/OQ-008/OQ-009 and Derived RN-023 are not resolved.
