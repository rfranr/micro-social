# Relationships and cardinalities

| Relationship | Conceptual multiplicity | Status |
|---|---|---|
| Platform → Community | One to many | Working model |
| Community → Event | One to many | Working model; cross-community events unresolved |
| Event → Social Space | One to many | Accepted; minimum number of spaces unresolved |
| User ↔ Community | Many to many via Subscription | Accepted |
| User ↔ Event | Many to many via Event Interest | Accepted |
| User ↔ Social Space | Many to many via Participation | Accepted |
| Node → Owner | One or more owners per node | Accepted; owner removal/transfer details unresolved |
| Social Space → Creator | One identifiable originating actor | Accepted |
| Node → Capability | Multiple configurable capabilities | Accepted |

Subscriptions, interests and participations need not imply each other. Participation requires authorization under applicable access policies once those policies are specified. Social interactions take place only between users sharing the relevant social space.

For the [approved bounded ownership contract](../../specification/ownership.md#bounded-ownership-contract), owner identity is `(kind, actorId)` for humans and automated actors. Effective authority is the union of explicitly supplied direct owners on the existing root-to-target path. Nonempty direct-owner sets are an unverified caller obligation, not an implemented assignment or last-owner rule.

Creator, owner, organizer relationship and reputation are distinct concepts. The organizer's relationship to an event may confer different perceived value, but its verification process and privileges beyond ownership are undecided.
