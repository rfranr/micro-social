# DD-007 — Optional restricted access

**Grammar**: @traceability

## Decision

**Type**: DOMAIN_DECISION \
**UID**: DD-007 \
**Status**: Accepted direction; detailed semantics proposed except the bounded RF-018 clarification below

Support optional discovery/access distinctions and restricted social spaces, including invitation or approval as candidate mechanisms.

## Candidates requiring confirmation

**Type**: SECTION

Public/restricted visibility, open/approval/invitation access, open default, hierarchical conjunction of access constraints and intersection of visibility grants, owner bypass and invitation lifecycle.

## Trace

**Type**: SECTION

DP-008, RF-018, RN-026–027.

Human accepted the idea of optional restrictions. Exact policy composition and defaults were initially suggested but not explicitly confirmed.

## RF-018 bounded clarification — human approved

**Type**: SECTION

The [approved local invitation contract](../../verification/reviews/restricted-access-review.md#human-approved-continuation) now selects open/invitation-only Social Space policies, absent policy meaning open, explicit snapshot policy data, user invitations managed equally by direct/inherited owners, self-acceptance, idempotent issuance/acceptance and revocation of pending or accepted invitations. No owner access bypass or participation is implied. Configuration operations, approval requests, expiry, authentication and ancestor policy composition remain excluded. RN-027 remains Proposed; broader OQ-006 questions remain open.

Trace: [Gherkin](../specification/restricted-access.feature), [CEL](../specification/restricted-access.yaml), [contract](../specification/restricted-access.md#restricted-access-contract).
