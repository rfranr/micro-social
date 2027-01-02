# Conceptual model

## Governance hierarchy

```mermaid
flowchart TD
    P[Platform] --> C[Community]
    C --> E[Event]
    E --> S[Social Space]
```

This is a conceptual hierarchy, not a database schema or object-oriented inheritance model. All four nodes share ownership and capability composition behavior. Visibility and access policies are an accepted optional direction. The [bounded RF-018 access model](../specification/restricted-access.md#restricted-access-contract) now supplies local Social Space open/invitation-only policy data and per-space user invitations (pending/accepted). It reuses the ownership hierarchy solely for invitation management authority, not policy composition. No policy means open; owners do not bypass access restrictions and eligibility is not participation. Visibility and broader policy semantics remain pending; RN-027 remains Proposed.

For the bounded single-parent capability slice, the [minimal configured/effective state and operation contracts](../specification/capabilities.md#minimal-domain-state) refine this model without adding an implementation model. Their bounded TypeScript model is provisionally approved for implementation; [acceptance derivations and unresolved decisions](../specification/capabilities.md#capability-contract-review) delimit readiness.

The [bounded ownership model](../../implementation/domain/ownership.ts) reuses the same capability hierarchy rather than adding parent links. Explicit owners are composite actor `(kind, actorId)` identities, independent of creator provenance. Direct and inherited owners have equal local capability-configuration authority, with no upward/sibling propagation and no bypass of ancestor capability restrictions. See the [approved contract and unverified caller obligations](../specification/ownership.md#bounded-ownership-contract) and [conformance evidence](../specification/ownership.md#ownership-implementation-and-conformance-evidence). Owner management and application-wide authorization remain excluded.

The [bounded persistent-community model](../../implementation/domain/communities.ts) projects identity and thematic information with [create/inspect contracts](../specification/communities.md#persistent-community-contracts). Its lifetime is independent of event existence; it is not a full governance node, event-association model or storage implementation. See [acceptance and conformance evidence](../specification/communities.md#persistent-community-readiness-review).

The [bounded event-incorporation model](../../implementation/domain/events.ts) reuses the community snapshot and records event identity, description, one existing community reference and actor provenance. Its [approved contracts](../specification/events.md#event-incorporation-contracts) do not impose a permanent global single-community restriction, require/create social spaces, or implement scheduling. Actor provenance implies neither ownership nor authorization; see [acceptance and conformance evidence](../specification/events.md#event-incorporation-functional-review).

The [bounded social-space model](../../implementation/domain/social-spaces.ts) extends the existing event snapshot with independently identified spaces referencing an existing event and explicit creator provenance. Its [creation contract](../specification/social-spaces.md#social-space-creation-contract) preserves prior spaces, events and communities and has no one-space-per-event restriction. Creator provenance reuses existing actor identity/kind without implying ownership or authority; no full governance node, participation, opening, lifecycle or automatic trigger is implemented. The unchanged operation also satisfies [RF-011's approved bounded independence](../specification/social-spaces.md#independence-acceptance-verification): distinct IDs even with equal event/creator data, per-space association/provenance and preservation of prior state during creation. Independence of participation, capabilities, ownership and lifecycle remains for future iterations; RF-013 remains separate. See also [RF-012 conformance evidence](../specification/social-spaces.md#social-space-implementation-and-conformance-evidence).

## Social relationships

```mermaid
flowchart LR
    U[User] --> SUB[Subscription]
    SUB --> C[Community]
    U --> INT[Event Interest]
    INT --> E[Event]
    U --> PART[Participation]
    PART --> S[Social Space]
    C --> E
    E --> S
    S --> CAP[Contextual capabilities and interaction]
    A[Actor] -->|creates| S
```

Subscription, Event Interest and Participation are distinct and independently established. Ownership is independent of participation; a creator need not remain an owner. The association between an event and a social space is distinct from possible event decomposition (e.g. festival and concerts); nested events are not adopted.

## Persistence boundaries

Persistent: user identities, thematic communities, subscriptions, user antiquity and permitted aggregate activity summaries.

Temporary: events, event interests, social spaces, participations, conversations and shared contextual data such as locations.

The [RF-016 approved bounded history](../requirements/functional.md#rf-016) stores only user ID and aggregate removed-Social-Space count, independent of surviving events/spaces. The [typed summary and removal operation](../../implementation/domain/ephemeral-context-removal.ts) atomically count unique current participants during successful removal, not users who left earlier. No contextual identities, relationships or content are retained in the summary. Broader fields, retention and privacy-management policy remain open in OQ-004.

## Example

A large music festival may have a general social space, a space for attendees traveling from Barcelona, and a space created by its organizer. Creators can differ in provenance, authority and history; the platform need not assign a score or ranking at this stage.
