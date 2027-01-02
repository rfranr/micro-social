# Candidate functional scenarios

**Grammar**: @traceability

These are illustrative acceptance scenarios derived from the discussion, not executable tests or newly approved requirements.

## SC-001

**Type**: SCENARIO \
**UID**: SC-001
**Relations**:
- **Type**: `Parent` \
  **ID**: `RN-001` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-002` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-003` \
  **Role**: `Illustrates`

Given two subscribers with no shared space, when they attempt platform social interaction, then it is not permitted.

## SC-002

**Type**: SCENARIO \
**UID**: SC-002
**Relations**:
- **Type**: `Parent` \
  **ID**: `RF-013` \
  **Role**: `Illustrates`

Given a future concert, when a user joins an open pre-event social space, then interaction is possible before the concert starts.

## SC-003

**Type**: SCENARIO \
**UID**: SC-003
**Relations**:
- **Type**: `Parent` \
  **ID**: `RN-004` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-005` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-006` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-007` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-011` \
  **Role**: `Illustrates`

Given a festival, when two authorized creators establish distinct spaces, then each can have its own participants and capabilities.

## SC-004

**Type**: SCENARIO \
**UID**: SC-004
**Relations**:
- **Type**: `Parent` \
  **ID**: `RN-009` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-012` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `CAP-CHANGE` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `CAP-INSPECT` \
  **Role**: `Uses observations from`

Given Map effective at all three non-root levels, when the Event disables Map, then its spaces cannot use Map but retain local selections.

## SC-005

**Type**: SCENARIO \
**UID**: SC-005
**Relations**:
- **Type**: `Parent` \
  **ID**: `RN-012` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `CAP-CHANGE` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `CAP-INSPECT` \
  **Role**: `Uses observations from`

Given Map suspended by an ancestor, when availability is restored and other constraints allow it, then preserved selections can become effective again.

## SC-006

**Type**: SCENARIO \
**UID**: SC-006
**Relations**:
- **Type**: `Parent` \
  **ID**: `RN-014` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-015` \
  **Role**: `Illustrates`

Given owner A of an Event and owner B of one child space, when B attempts to administer a sibling or parent, then ownership alone does not grant authority.

## SC-007

**Type**: SCENARIO \
**UID**: SC-007
**Relations**:
- **Type**: `Parent` \
  **ID**: `RN-024` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-009` \
  **Role**: `Illustrates`

Given inherited and direct space owners, when either edits local capabilities, then local authority is equivalent and ancestor restrictions still apply.

## SC-008

**Type**: SCENARIO \
**UID**: SC-008
**Relations**:
- **Type**: `Parent` \
  **ID**: `RN-017` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-018` \
  **Role**: `Illustrates`

Given a user with no thematic subscription, when they join an eligible space, then no thematic subscription is automatically created.

## SC-009

**Type**: SCENARIO \
**UID**: SC-009
**Relations**:
- **Type**: `Parent` \
  **ID**: `RN-020` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-021` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-022` \
  **Role**: `Illustrates`

Given a user following an event, when they choose not to join a space, then event interest remains valid.

## SC-010

**Type**: SCENARIO \
**UID**: SC-010
**Relations**:
- **Type**: `Parent` \
  **ID**: `RF-003` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RF-009` \
  **Role**: `Illustrates`

Given a community with no events, when a new event is incorporated, then subscribers can receive notice of it.

## SC-011

**Type**: SCENARIO \
**UID**: SC-011
**Relations**:
- **Type**: `Parent` \
  **ID**: `RF-008` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `RN-025` \
  **Role**: `Illustrates`

Given a closed social context, when its removal lifecycle completes, then its participation and conversation relationships do not persist; permitted individual summaries may remain.

## SC-012

**Type**: SCENARIO \
**UID**: SC-012
**Relations**:
- **Type**: `Parent` \
  **ID**: `RN-026` \
  **Role**: `Illustrates`
- **Type**: `Parent` \
  **ID**: `OQ-006` \
  **Role**: `Open issue`

Given an optional invitation-only space, when a user lacks an applicable invitation, then access is restricted under the eventual policy semantics.
