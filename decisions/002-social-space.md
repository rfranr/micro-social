# DD-002 — Separate Event and Social Space


## Context
Users may wish to interact before a concert begins, and a macrofestival may require multiple social groupings.

## Decision

**UID**: DD-002 \
**Status**: Accepted

Separate the external occurrence (Event) from the temporary virtual context (Social Space). One event may have multiple spaces. Their social lifecycle is distinct from the occurrence. Spaces may be created by a combination of the platform and human actors, including users and organizers, and record their creator.

### Bounded RF-012 clarification

The human explicitly approved all three [OQ-015](../discovery/open-questions.md#oq-015--rf-012-social-space-creation-semantics) points: fresh caller-supplied space identity, existing event identity and explicit creator provenance; reuse of existing actor identity/kind (`user` for humans including organizers, `automated-agent` for automatic/platform actors); and valid state, freshness, existing event and external eligibility as preconditions. Organizer is a role, not an actor kind. Space creator provenance is independent of event provenance and confers neither ownership nor authority. Preserve all prior spaces, events and communities; impose no one-space-per-event restriction. Duplicate identity handling, authorization, ownership, participation, opening, automatic triggers and lifecycle semantics remain outside this iteration. RF-011/RF-013 remain separate.

## Alternatives
One-to-one event/chat model; multiple spaces; event decomposition. Multiple spaces are accepted; event hierarchy is not adopted.

## Pending
Post-event delta, deletion ordering, detailed creation permissions, organizer verification, provenance display, and minimum space count.

## Trace
DP-003, RF-007–008, RF-011–013, RN-004–007.

Human approved time separation, multiple spaces for macrofestivals and combined creation sources with provenance.
