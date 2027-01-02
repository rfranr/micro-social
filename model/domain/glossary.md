# Ubiquitous language

**Grammar**: @traceability

The grouping below is a navigation view of the existing conceptual governance hierarchy. Relationship cardinalities and their approval status are owned by [Relationships and cardinalities](relationships.md); heading nesting does not decide unresolved multiplicities, imply implementation inheritance or introduce extra functional constraints.

## Governance hierarchy

**Type**: SECTION

### Platform

**Type**: DOMAIN_ENTITY \
**UID**: DC-PLATFORM

Root of the conceptual governance hierarchy and provider of the capability catalog.

#### Community

**Type**: DOMAIN_ENTITY \
**UID**: DC-COMMUNITY

Persistent thematic container for events and subscriptions. Not an independent context for social interaction.

##### Event

**Type**: DOMAIN_ENTITY \
**UID**: DC-EVENT

A scheduled real-world or online occurrence, independent of its virtual social spaces.

###### Social Space

**Type**: DOMAIN_ENTITY \
**UID**: DC-SOCIAL-SPACE

Temporary virtual context of interaction associated with one event; multiple spaces may exist per event.

## Actors and roles

**Type**: SECTION

### Actor

**Type**: ACTOR \
**UID**: DC-ACTOR

Conceptual subject capable of an action, including users, automated agents and the platform. This is not a class hierarchy.

### User

**Type**: ACTOR \
**UID**: DC-USER

Persistent individual identity.

### Creator

**Type**: DOMAIN_CONCEPT \
**UID**: DC-CREATOR

Identifiable actor that originally created an object, particularly a social space.

### Owner

**Type**: DOMAIN_CONCEPT \
**UID**: DC-OWNER

Actor holding explicit direct contextual ownership of a node; bounded identity is the combination of actor kind and actorId, independently of creator provenance.

## Other domain concepts

**Type**: SECTION

### Subscription

**Type**: DOMAIN_CONCEPT \
**UID**: DC-SUBSCRIPTION

Persistent thematic interest in a community, supporting discovery and notifications. Supersedes the earlier term Membership.

### Event Interest

**Type**: DOMAIN_CONCEPT \
**UID**: DC-EVENT-INTEREST

Temporary relationship expressing interest in an event without requiring social participation.

### Participation

**Type**: DOMAIN_CONCEPT \
**UID**: DC-PARTICIPATION

Temporary relationship between a user and a social space, enabling contextual interaction subject to its policies.

### Capability

**Type**: DOMAIN_CONCEPT \
**UID**: DC-CAPABILITY

Independent contextual functionality, e.g. chat, map, floorplan or live comments.

### Node

**Type**: DOMAIN_CONCEPT \
**UID**: DC-NODE

Conceptual common behavior of Platform, Community, Event and Social Space in the governance hierarchy. Not an implementation inheritance decision.

### Configured capabilities

**Type**: DOMAIN_CONCEPT \
**UID**: DC-CONFIGURED-CAPABILITIES

Capabilities selected locally at a node.

### Effective capabilities

**Type**: DOMAIN_CONCEPT \
**UID**: DC-EFFECTIVE-CAPABILITIES

Configured capabilities that remain available under all ancestor restrictions.

### Effective authority

**Type**: DOMAIN_CONCEPT \
**UID**: DC-EFFECTIVE-AUTHORITY

Direct ownership plus ownership inherited from ancestors.

### Reputation

**Type**: DOMAIN_CONCEPT \
**UID**: DC-REPUTATION

Potential persistent individual summary of activity; scoring and use are undecided.

### Visibility policy

**Type**: DOMAIN_CONCEPT \
**UID**: DC-VISIBILITY-POLICY

Controls who can discover a node.

### Access policy

**Type**: DOMAIN_CONCEPT \
**UID**: DC-ACCESS-POLICY

Controls who can establish relevant functional relations with a node.
