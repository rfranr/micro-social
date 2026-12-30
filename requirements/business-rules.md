# Business rules

Only Accepted rules constitute the current baseline. Derived rules are plausible consequences to confirm before normative formalization.

| ID | Status | Rule | Trace |
|---|---|---|---|
| RN-001 | Accepted | Every social interaction is scoped to an event-associated Social Space. | DD-001, DD-002 |
| RN-002 | Accepted | Interacting users share the relevant Social Space. | DD-001, DD-002 |
| RN-003 | Accepted | A community subscription alone does not enable social interaction. | DD-001 |
| RN-004 | Accepted | Every Social Space is associated with an Event. | DD-002 |
| RN-005 | Accepted | Every Social Space has an identifiable creator. | DD-002 |
| RN-006 | Accepted | An Event may have multiple Social Spaces. | DD-002 |
| RN-007 | Accepted | Social Space creation may be automatic or human-initiated. | DD-002 |
| RN-008 | Derived | The Platform provides a catalog of capabilities. | DD-003 |
| RN-009 | Accepted | Effective capabilities cannot exceed effective capabilities of the immediate parent or any ancestor. | DD-003 |
| RN-010 | Accepted | Nodes may compose a local selection of available capabilities. | DD-003 |
| RN-011 | Accepted | Sibling spaces can have distinct capability selections. | DD-003 |
| RN-012 | Accepted | Ancestor restrictions suspend effective capabilities without erasing descendant configuration. | DD-003 |
| RN-013 | Accepted | A node can have one or multiple direct owners. | DD-004 |
| RN-014 | Accepted | Owners have authority over their node and its descendants. | DD-004 |
| RN-015 | Accepted | Authority does not propagate upward or to siblings outside the owned subtree. | DD-004 |
| RN-016 | Accepted | Subscription does not require social participation. | DD-006 |
| RN-017 | Accepted | Participation does not require thematic subscription. | DD-006 |
| RN-018 | Accepted | Participation does not automatically subscribe the user. | DD-006 |
| RN-019 | Derived | Unsubscribing does not itself terminate participation. | DD-006 |
| RN-020 | Accepted | Users may express interest in events. | DD-006 |
| RN-021 | Accepted | Event interest enables event following without social participation. | DD-006 |
| RN-022 | Accepted | Subscription, event interest and participation are independent. | DD-006 |
| RN-023 | Derived | Event deletion removes its interest relationships. | DD-002, DD-006 |
| RN-024 | Accepted | Direct and inherited owners have equal local configuration authority. | DD-004 |
| RN-025 | Accepted | Persistent individual activity summaries are permitted; contextual social activity remains ephemeral. | DD-005 |
| RN-026 | Accepted | Restricted access is optional. | DD-007 |
| RN-027 | Proposed | Descendants cannot relax ancestral visibility or access constraints; precise policy composition requires approval. | DD-007 |

The earlier IDs RN-001–023 and RF-001–010 are retained where practical; wording reflects the latest agreed domain vocabulary. No invariant has yet been formally verified.

RN-009 and RN-012 structured specification: [traceability and original excerpts](../specification/requirements.md).
