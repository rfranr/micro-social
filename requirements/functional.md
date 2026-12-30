# Functional requirements

Baseline statuses: **Accepted** for explicit intent or approval, **Derived** for interpretations requiring review, **Proposed** for pending detail. Earlier conversational descriptions have been reconciled with later decisions.

| ID | Status | Requirement | Trace |
|---|---|---|---|
| RF-001 | Accepted | Support persistent thematic communities. | DD-001 |
| RF-002 | Accepted | Users may subscribe to communities. | DD-001, DD-006 |
| RF-003 | Accepted | Communities can exist without events. | DD-001 |
| RF-004 | Accepted | Users or automated agents can incorporate events. | VP-001 |
| RF-005 | Accepted | Users may express interest in events independently of other relations. | DD-006 |
| RF-006 | Accepted | Users may participate in social spaces and use available contextual capabilities. | DD-002, DD-003 |
| RF-007 | Accepted | Completed events are removed; exact timing is open. | DD-002, OQ-001 |
| RF-008 | Accepted | Event and social-space relationships are ephemeral and removed with their context. | DD-002, DD-005 |
| RF-009 | Accepted | Subscribers can receive notifications about new or upcoming community events. | DD-001 |
| RF-010 | Accepted | Events can be scheduled in the future. | DD-002 |
| RF-011 | Accepted | One event can support multiple independent social spaces. | DD-002 |
| RF-012 | Accepted | Social spaces can be created automatically or by human actors, with identifiable provenance. | DD-002 |
| RF-013 | Accepted | A social space can open before the associated occurrence. | DD-002 |
| RF-014 | Accepted | Compose and suspend capabilities hierarchically. | DD-003 |
| RF-015 | Accepted | Nodes can have multiple owners with inherited authority. | DD-004 |
| RF-016 | Accepted | Preserve individual history summaries independently of removed social contexts. | DD-005 |
| RF-017 | Accepted | Offer event-specific following independently of participation and subscriptions. | DD-006 |
| RF-018 | Accepted | Support optional restricted access, including invitation or approval mechanisms. | DD-007 |
| RF-019 | Proposed | Send event-specific change notifications to interested users; timing and preferences pending. | DD-006, OQ-008 |

Capability examples (not mandatory implementations): group chat, real-time participant map, venue floorplan, and live film comments.

RF-014 structured specification: [traceability and original excerpts](../specification/requirements.md).
