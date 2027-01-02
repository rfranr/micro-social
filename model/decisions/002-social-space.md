# DD-002 — Separate Event and Social Space

**Grammar**: @traceability

## Context

**Type**: SECTION

Users may wish to interact before a concert begins, and a macrofestival may require multiple social groupings.

## Decision

**Type**: DOMAIN_DECISION \
**UID**: DD-002 \
**Status**: Accepted

Separate the external occurrence (Event) from the temporary virtual context (Social Space). One event may have multiple spaces. Their social lifecycle is distinct from the occurrence. Spaces may be created by a combination of the platform and human actors, including users and organizers, and record their creator.

### Bounded RF-012 clarification

**Type**: SECTION

The human explicitly approved all three [OQ-015](../discovery/open-questions.md#oq-015-rf-012-social-space-creation-semantics) points: fresh caller-supplied space identity, existing event identity and explicit creator provenance; reuse of existing actor identity/kind (`user` for humans including organizers, `automated-agent` for automatic/platform actors); and valid state, freshness, existing event and external eligibility as preconditions. Organizer is a role, not an actor kind. Space creator provenance is independent of event provenance and confers neither ownership nor authority. Preserve all prior spaces, events and communities; impose no one-space-per-event restriction. **Subsequent v0.3 approval supersedes the identity preconditions:** duplicate space identity or nonexistent event must throw a plain `Error`, preserving the entire input state. Otherwise valid state, actor kind and external eligibility remain unverified caller obligations. Other invalid-input outcomes, authorization, ownership, participation, opening, automatic triggers and lifecycle semantics remain outside this iteration. RF-011/RF-013 remain separate.

### Bounded RF-013 clarification

**Type**: SECTION

The human explicitly approved a bounded early-opening operation: opening is explicit, not scheduling or automatic activation; the existing space records a caller-supplied safe-integer UTC epoch-millisecond `openedAt`; its associated event must have an RF-010 schedule and `openedAt` must be strictly earlier than occurrence start. Missing space, unscheduled event, already opened target, invalid instant or instant at/after occurrence start rejects with a plain `Error` and entire-input preservation. Success preserves all unrelated state, event data and creator provenance. This strict boundary is local to this operation and does not prohibit other future opening policies. No system clock, pre-delta, automatic opening, closing, participation, cancellation or rescheduling is introduced. OQ-001 remains open for all remaining lifecycle semantics.

### Bounded RF-011 clarification

**Type**: SECTION

The human explicitly approved [OQ-016](../discovery/open-questions.md#oq-016-rf-011-meaning-of-independent-social-spaces): spaces retain distinct identities even when sharing an event and creator; each retains its own event association and creator provenance; creating another space preserves all existing state. This is independence of the existing bounded records under creation. Independence of participation, capabilities, ownership and lifecycle remains subject to future functional iterations. The subsequent RF-012 v0.3 identity checks apply to this same operation; otherwise valid state and eligibility remain caller obligations. Full-snapshot validation, authorization and storage remain excluded. Reuse RF-012's model and operation; no new runtime behavior is required by this clarification.

## Alternatives

**Type**: SECTION

One-to-one event/chat model; multiple spaces; event decomposition. Multiple spaces are accepted; event hierarchy is not adopted.

## Pending

**Type**: SECTION

Post-event delta, deletion ordering, detailed creation permissions, organizer verification, provenance display, and minimum space count.

## Trace

**Type**: SECTION

DP-003, RF-007–008, RF-011–013, RN-004–007.

Human approved time separation, multiple spaces for macrofestivals and combined creation sources with provenance.
