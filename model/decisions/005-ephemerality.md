# DD-005 — Ephemeral social data and persistent individual history

**Grammar**: @traceability

## Decision

**Type**: DOMAIN_DECISION \
**UID**: DD-005 \
**Status**: Accepted

Event-associated relationships and social-context data disappear when their temporary lifecycle ends. Individual identity, antiquity and permitted activity summaries may persist. Individual history is independent of retaining social conversations or participant relationships.

### Bounded RF-008 clarification

**Type**: SECTION

The human approved explicit caller-invoked social-space removal of the target space's participation, invitations, local access policy, direct ownership and capability node; rejection for missing space, missing associated event or descendant hierarchy nodes; no descendant/event cascade; and preservation of the event, interests and unrelated state. The original approval preserved individual history without generating summaries; the subsequent [RF-016 approved extension](../requirements/functional.md#rf-016) supersedes that history-only boundary. Caller readiness and authorization remain unverified. OQ-001/OQ-004 remain open outside the approved boundaries. See [RF-008 contract and evidence](../specification/social-spaces.md#rf-008-ephemeral-context-removal).

## Alternatives

**Type**: SECTION

Strict deletion of every activity-derived attribute; keeping full social history; preserving individual summaries.

## Pending

**Type**: SECTION

Retention timing, privacy-management operations, additional summary fields, reputation computation and broader event/space deletion coordination. The bounded user-ID/removed-space-count summary and atomic update are now approved in [RF-016](../requirements/functional.md#rf-016).

## Trace

**Type**: SECTION

DP-007, RF-007–008, RF-016, RN-025.

Human accepted retaining activity summaries to distinguish new and experienced users. No reputation scoring system was approved.
