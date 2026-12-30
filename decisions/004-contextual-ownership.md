# DD-004 — Contextual ownership

Status: Accepted

## Decision
A node can have multiple direct owners. Authority is inherited by descendants through the governance hierarchy. Direct and inherited owners have equivalent authority over local configuration. Authority does not propagate to ancestors or sibling subtrees.

Creator, owner, effective authority and reputation are conceptually distinct. A superior owner seeking to enforce a capability restriction may change the superior node; effective capability composition handles its descendants.

## Alternatives
Global administrators only; direct owners only; inherited owners with precedence; inherited owners with equal local authority.

## Pending
Transfers, owner removal, organizer verification, exact permission actions and last-owner constraints.

## Trace
DP-006, RF-015, RN-013–015, RN-024.

Human proposed transitive node ownership and approved equal local authority.
