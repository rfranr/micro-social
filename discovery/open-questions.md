# Open questions

These are unresolved decisions, not automatically approved requirements.

| ID | Question |
|---|---|
| OQ-001 | Can a social space remain active after its occurrence ends? What pre/post deltas, defaults and removal order preserve the event association until the last space closes? How do cancellation/rescheduling affect spaces? |
| OQ-002 | Can events belong to multiple thematic communities? Can events be nested (festival/concert)? Is an event allowed to exist with no social spaces? **RF-004 bounded clarification:** the human approved incorporation into one existing community without requiring or creating a social space for this iteration. This is not a permanent global multi-community restriction or a resolution of broader association/nesting/minimum-space policy. See [RF-004](../requirements/functional.md#rf-004) and [contracts](../docs/domain/policies.md#event-incorporation-contracts). |
| OQ-003 | Which actors may register events and create spaces under each node? How are organizers identified or verified? **RF-004 bounded clarification:** users and automated agents use the same domain transformation with eligibility external. Retained actor identity/kind is provenance, not ownership or authorization. The broader permission/organizer policy remains open; see [RF-004](../requirements/functional.md#rf-004). |
| OQ-004 | What persistent individual history fields are allowed, and how should retention protect ephemeral social data and user privacy? Is reputation evaluated, and if so how? |
| OQ-005 | Can unavailable capabilities be selected for the first time? What happens to in-flight operations, existing data, dependencies and reactivation when capabilities are suspended? Capability-contract review also exposes unspecified catalog boundaries: does a root catalog change disable an existing capability or change membership, what identities and initial/default selections are admissible, and what happens to retained selections on permanent removal? See the [bounded contracts and human-review decisions](../specification/README.md#human-decisions-and-implementation-readiness); these are questions, not adopted semantics. |
| OQ-006 | Confirm visibility/access defaults and inherited semantics, identity of allowed subjects, invitation/approval lifecycle, revocation and owner exceptions. |
| OQ-007 | What ownership privileges apply beyond local configuration? How are owners added, removed or transferred, and how is the last owner handled? |
| OQ-008 | What notifications exist for subscriptions and event interests, including user preferences and event changes? |
| OQ-009 | What are the exact interaction, joining/leaving, moderation, reporting, consent and location-sharing requirements? |
| OQ-010 | Which capabilities, scenarios and testable success criteria define the first indie-music proof of concept? |
| OQ-011 | Which DSL or equivalent structured representation best captures the approved relationships, policies and transitions? Where justified, which formal techniques or languages would support verification? |
| OQ-012 | **Resolved for this iteration by human clarification:** persistence means community functional lifecycle independent of events. An in-memory domain model is approved; storage, process-restart durability and infrastructure are excluded. No database, repository abstraction or persistence adapter is to be introduced. See the [bounded contracts](../docs/domain/policies.md#persistent-community-contracts) and [review](../specification/README.md#persistent-community-readiness-review). No other open question is closed. |
| OQ-013 | **Resolved by explicit human approval:** subscribing is idempotent; an existing user-community pair succeeds without changing domain state, and each pair has at most one subscription. See [DD-006](../decisions/006-independent-user-relations.md#community-subscription-clarification), [RF-002](../requirements/functional.md#rf-002) and the [subscription review](../specification/README.md#community-subscription-functional-review). Unsubscribe remains outside this iteration; RN-019 remains Derived. |

## OQ-014 — RF-010 scheduling semantics

**Status:** Resolved for this iteration by explicit human approval of the bounded contract and clarifications recorded in [RF-010](../requirements/functional.md#rf-010). The initial questions below are historical, not remaining blockers. See [RF-010](../requirements/functional.md#rf-010) and the [functional review](../specification/README.md#event-scheduling-functional-review).

1. Does a schedule require both occurrence start and end, or only start? Must end be strictly later than start?
2. What time representation, precision and boundary define “future”? May the bounded domain use integer UTC Unix epoch milliseconds and an explicit caller-supplied reference instant, with start strictly greater than that instant (equality is not future), leaving time-zone/date-string conversion outside this slice?
3. May scheduling be a separate transformation on an existing unscheduled RF-004 event, preserving incorporation unchanged? Are rescheduling, repeat scheduling and cancellation outside this iteration, or must any be specified now?
4. May existing identity, valid instants, an admissible future interval and external eligibility be partial-contract preconditions, leaving invalid/missing identity and invalid-time outcomes unspecified rather than inventing validation/error policy?

The human approved the proposed bounded continuation: both start/end required for this iteration only; all instants must be JavaScript safe integers; strict future/order comparisons apply at scheduling time only. Existing event data/provenance and other events must be preserved. Rescheduling, cancellation, lifecycle transitions, timers and automatic deletion remain outside scope. No scheduling-actor authority is inferred from incorporation provenance. OQ-001's social-space timing and deletion questions remain open.

## OQ-015 — RF-012 social-space creation semantics

**Status:** Resolved for this iteration by explicit human approval of all three points below. These questions are historical; see the [existing functional review and approved continuation](../specification/README.md#social-space-creation-functional-review).

1. May the bounded creation data be only a fresh caller-supplied space identity, an existing event identity and creator provenance, with no name/description or other required fields?
2. May existing `EventProvenance` be reused unchanged: human creators (including organizers) use `kind: 'user'`, and automatic/platform creation uses `kind: 'automated-agent'` with an identifiable caller-supplied actor ID? This would not introduce an organizer role, a platform actor kind or automatic triggering policy.
3. May valid state, fresh space identity, existing event and external eligibility be partial-contract preconditions, leaving invalid-input/repeated-identity outcomes unspecified? No schedule prerequisite or timing behavior is proposed; creation is not opening/activation.

The human approved a separate pure create transformation preserving existing spaces, complete event/community data and input snapshots, without a one-space-per-event restriction. Creator provenance is independent of event incorporation provenance and implies neither ownership nor authority. Organizer is a role, not a new actor kind; this slice records human organizers as `user` without modeling roles. Valid state, fresh identity, existing event and external eligibility are preconditions. Duplicate identity handling, authorization, ownership, participation, opening and lifecycle semantics remain outside this iteration. RF-011 and RF-013 remain separate iterations. OQ-003 permission/organizer questions and OQ-001 temporal/lifecycle questions remain open.

## OQ-016 — RF-011 meaning of independent social spaces

**Status:** Resolved for this iteration by explicit human approval of the bounded definition below. The initial question is historical; see the [existing assessment and conformance evidence](../specification/README.md#independent-social-spaces-assessment).

May this iteration define sufficient independence as **distinct space identities on the same event, each retaining its own event reference and explicit creator provenance, with creation of another space preserving every prior space, event, community and input snapshot**? Different spaces may have equal or different creator identity/kind; sharing an event or creator must not merge them. This is independence of the existing bounded records under creation, not independent behavior for operations that do not exist.

The human approved distinct space identities even when event and creator are shared, per-space retention of event association and creator provenance, and preservation of all existing state during creation. Reuse `SocialSpaceSnapshot`, `createSocialSpace` and the existing CEL `create` contract with extended Gherkin, executable acceptance coverage and RF-011/RN-006 traceability. Independence of participation, capabilities, ownership and lifecycle remains subject to future functional iterations. No authorization, opening, storage, concurrency or arbitrary-caller-mutation behavior is added. Readonly callers and existing partial-contract preconditions remain unchanged. Other open questions are not resolved.

Do not silently close questions while modeling, specifying, testing or implementing behavior. Record decisions and trace them to their human approval. Questions may remain open across iterations; identify which unresolved decisions affect the functional scope being implemented and resolve material ambiguities for that scope. No question is closed by this guidance.
