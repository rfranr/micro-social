# Candidate functional scenarios

These are illustrative acceptance scenarios derived from the discussion, not executable tests or newly approved requirements.

| ID | Given / When / Then | References |
|---|---|---|
| SC-001 | Given two subscribers with no shared space, when they attempt platform social interaction, then it is not permitted. | RN-001–003 |
| SC-002 | Given a future concert, when a user joins an open pre-event social space, then interaction is possible before the concert starts. | RF-013 |
| SC-003 | Given a festival, when two authorized creators establish distinct spaces, then each can have its own participants and capabilities. | RN-004–007, RN-011 |
| SC-004 | Given Map effective at all three non-root levels, when the Event disables Map, then its spaces cannot use Map but retain local selections. | RN-009, RN-012 |
| SC-005 | Given Map suspended by an ancestor, when availability is restored and other constraints allow it, then preserved selections can become effective again. | RN-012 |
| SC-006 | Given owner A of an Event and owner B of one child space, when B attempts to administer a sibling or parent, then ownership alone does not grant authority. | RN-014–015 |
| SC-007 | Given inherited and direct space owners, when either edits local capabilities, then local authority is equivalent and ancestor restrictions still apply. | RN-024, RN-009 |
| SC-008 | Given a user with no thematic subscription, when they join an eligible space, then no thematic subscription is automatically created. | RN-017–018 |
| SC-009 | Given a user following an event, when they choose not to join a space, then event interest remains valid. | RN-020–022 |
| SC-010 | Given a community with no events, when a new event is incorporated, then subscribers can receive notice of it. | RF-003, RF-009 |
| SC-011 | Given a closed social context, when its removal lifecycle completes, then its participation and conversation relationships do not persist; permitted individual summaries may remain. | RF-008, RN-025 |
| SC-012 | Given an optional invitation-only space, when a user lacks an applicable invitation, then access is restricted under the eventual policy semantics. | RN-026, OQ-006 |

For SC-004/SC-005, the [capability acceptance derivations](../specification/capabilities.md#derived-acceptance-tests) connect these Event-level examples to the existing Community-level Gherkin examples and the [domain operation contracts](../specification/capabilities.md#operation-contracts). The bounded TypeScript model is provisionally approved; these two capability scenarios now have [executable domain tests](../domain/capabilities.test.ts), without application-level Gherkin step bindings.

Deletion ordering, authorization details, notifications delivery and policy semantics must be resolved before treating all these scenarios as executable specifications.
