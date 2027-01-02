# Relationships and cardinalities

**Grammar**: @traceability

## Platform → Community

**Type**: DOMAIN_RELATION \
**UID**: DR-PLATFORM-COMMUNITY \
**Status**: Working model
**Relations**:
- **Type**: `Parent` \
  **ID**: `DC-PLATFORM` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-COMMUNITY` \
  **Role**: `Endpoint`

One to many

## Community → Event

**Type**: DOMAIN_RELATION \
**UID**: DR-COMMUNITY-EVENT \
**Status**: Working model; cross-community events unresolved
**Relations**:
- **Type**: `Parent` \
  **ID**: `DC-COMMUNITY` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-EVENT` \
  **Role**: `Endpoint`

One to many

## Event → Social Space

**Type**: DOMAIN_RELATION \
**UID**: DR-EVENT-SOCIAL-SPACE \
**Status**: Accepted; minimum number of spaces unresolved
**Relations**:
- **Type**: `Parent` \
  **ID**: `DC-EVENT` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-SOCIAL-SPACE` \
  **Role**: `Endpoint`

One to many

## User ↔ Community

**Type**: DOMAIN_RELATION \
**UID**: DR-USER-COMMUNITY \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DC-USER` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-COMMUNITY` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-SUBSCRIPTION` \
  **Role**: `Mediated by`

Many to many via Subscription

## User ↔ Event

**Type**: DOMAIN_RELATION \
**UID**: DR-USER-EVENT \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DC-USER` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-EVENT` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-EVENT-INTEREST` \
  **Role**: `Mediated by`

Many to many via Event Interest

## User ↔ Social Space

**Type**: DOMAIN_RELATION \
**UID**: DR-USER-SOCIAL-SPACE \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DC-USER` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-SOCIAL-SPACE` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-PARTICIPATION` \
  **Role**: `Mediated by`

Many to many via Participation

## Node → Owner

**Type**: DOMAIN_RELATION \
**UID**: DR-NODE-OWNER \
**Status**: Accepted; owner removal/transfer details unresolved
**Relations**:
- **Type**: `Parent` \
  **ID**: `DC-NODE` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-OWNER` \
  **Role**: `Endpoint`

One or more owners per node

## Social Space → Creator

**Type**: DOMAIN_RELATION \
**UID**: DR-SOCIAL-SPACE-CREATOR \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DC-SOCIAL-SPACE` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-CREATOR` \
  **Role**: `Endpoint`

One identifiable originating actor

## Node → Capability

**Type**: DOMAIN_RELATION \
**UID**: DR-NODE-CAPABILITY \
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \
  **ID**: `DC-NODE` \
  **Role**: `Endpoint`
- **Type**: `Parent` \
  **ID**: `DC-CAPABILITY` \
  **Role**: `Endpoint`

Multiple configurable capabilities

## Relationship boundaries

**Type**: SECTION

Subscriptions, interests and participations need not imply each other. Participation requires authorization under applicable access policies once those policies are specified. Social interactions take place only between users sharing the relevant social space.

For the [approved bounded ownership contract](../../specification/ownership.md#bounded-ownership-contract), owner identity is `(kind, actorId)` for humans and automated actors. Effective authority is the union of explicitly supplied direct owners on the existing root-to-target path. Nonempty direct-owner sets are an unverified caller obligation, not an implemented assignment or last-owner rule.

Creator, owner, organizer relationship and reputation are distinct concepts. The organizer's relationship to an event may confer different perceived value, but its verification process and privileges beyond ownership are undecided.
