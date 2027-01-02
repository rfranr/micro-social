# Event Interest

## Event-interest implementation and conformance evidence

**Functional review:** [DD-006](../decisions/006-independent-user-relations.md), [RF-005/RF-017](../requirements/functional.md#rf-005), RN-020/RN-021/RN-022 and OQ-001/OQ-008/OQ-009/OQ-013/RN-023 were reviewed against beyond-codegen-framework v0.3 at `f79f253b8f1804ff051c8698409542d38dc01ec0`. OQ-013 did not authorize interest idempotence. The human subsequently approved [OQ-017](../discovery/open-questions.md#oq-017-rf-005rf-017-event-interest-contract) in full, explicitly approving one interest/following relation, unique pairs, idempotence and missing-event plain Error rejection. Other open questions are unchanged.

**Trace and derivation:** [bounded contract](event-interest.md#event-interest-contract) ↔ [Gherkin](event-interest.feature) / [YAML + CEL](event-interest.yaml) ↔ [TypeScript model/implementation](../../implementation/domain/event-interest.ts) ↔ [manually derived executable acceptance tests](../../implementation/domain/event-interest.test.ts). Each artifact has nested UID range annotations for RF-005/RF-017/RN-020/RN-021/RN-022/DD-006; authoritative requirements link back to these artifacts. `validate.py` checks ranges, parses Gherkin and checks scenario/test names; Gherkin has no step runner. StrictDoc includes both new specification files without changing framework code or adding dependencies.

| Behavior / contract boundary | Executable evidence |
|---|---|
| New interest without subscription, space, schedule or participation | First acceptance case uses an unscheduled target and no subscription/space fields; exact returned keys and data are checked. |
| Unique pairs and explicit idempotence | Repeated interest plus every two-user/two-event valid subset (16 subsets × 4 requests): exact set union, unique-pair counts, unchanged repeat and input snapshots. |
| Independent users/events and unrelated state | Scheduled and unscheduled events share a fixture with unrelated subscription and space data; full non-interest frame equality includes complete events, communities and provenance. |
| Identity boundaries | Empty user/event strings, `__proto__`, and delimiter-collision pairs; absent membership is false and inspection remains read-only. |
| Actual invalid operations | Both real operations throw the exact plain Error constructor for missing events in empty, populated and already-interested snapshots; entire input is compared before/after. |
| Independent conformance oracle | Existing Python validator evaluates unchanged YAML CEL against 320 actual implementation observations: 128 additions, 128 inspections, 64 missing-event rejections, spanning ordinary and empty/prototype-like identities. Every observation checks the complete non-interest frame and input non-mutation. |
| Oracle negative checks, not implementation rejection evidence | Deliberately changed frames, missing/duplicate/extra pairs, wrong inspection result and missing Error are rejected by CEL; these supplement, not substitute for, actual rejected calls. |

**Guarantors and limitations:** domain operations enforce requested event existence and preserve pair uniqueness from valid snapshots, exact addition, idempotence, read-only inspection and all supplied unrelated state. The caller guarantees otherwise valid snapshots, readonly use and external eligibility; no production guarantor is implemented or verified. Invalid snapshots are not validated. Participation operations remain absent; RN-022 and DD-006 remain Partial. Existing APIs retain their bounded projections; no aggregate, persistence, authentication, authorization, notifications, interest removal, automatic expiry or event-deletion effects are introduced. A temporary conceptual relation is not evidence of implemented cleanup. OQ-001/OQ-008/OQ-009 and Derived RN-023 retain their status.

**Verification:** `npm run verify` passes 53 Node acceptance/regression tests, 30 specification tests (including actual event-interest conformance above) and TypeScript compilation. The traceability LSP's 10 protocol/regression tests, `pip check`, and StrictDoc export also pass. Exported navigation is inspected for the new specification-to-requirement links; no browser/editor integration is claimed. Implementation metadata is updated only after these results; generated HTML is not committed.


## Event-interest contract

**Approved:** [OQ-017](../discovery/open-questions.md#oq-017-rf-005rf-017-event-interest-contract), realizing [RF-005](../requirements/functional.md#rf-005), [RF-017](../requirements/functional.md#rf-017), RN-020/RN-021 and the bounded RN-022/DD-006 independence.

Event interest and event-specific following are one relation `{userId, eventId}`, with no separate identity. Reuse `UserId` and the existing event snapshot/identity; no new user model. `expressEventInterest` adds exactly one absent pair, or succeeds unchanged for an existing pair. Pair uniqueness and idempotence are explicitly human-approved for this relation, not inferred from subscriptions. `inspectEventInterest` returns pair membership, including `false` for an absent pair in an existing event. Both operations throw a plain `Error` for a nonexistent event before changing state.

The operations guarantee existing-target checks, unique-pair preservation from valid state, exact addition, read-only inspection, complete input preservation and unchanged unrelated fields (including supplied subscriptions and spaces). No subscription, participation, schedule or space is required; scheduled events are equally eligible. Opaque strings including empty identities have no additional validation. There are no clocks or time-dependent restrictions.

Callers guarantee otherwise valid snapshots (unique interest pairs referring to existing events and otherwise valid event/community data), readonly use and external eligibility. No production boundary establishes or verifies these obligations; malformed snapshots are not validated and their outcomes are not specified. This is a bounded in-memory contract, not full invalid-state handling. Participation operations remain absent, so their independence cannot be verified. Existing domain operations use bounded projections, not a new aggregate or orchestration layer.

[Model and implementation](../../implementation/domain/event-interest.ts), [Gherkin](event-interest.feature), [YAML + CEL](event-interest.yaml), [acceptance tests](../../implementation/domain/event-interest.test.ts), and [conformance evidence/limits](event-interest.md#event-interest-implementation-and-conformance-evidence) form the navigable trace. Removing interest, notifications, event-deletion effects, participation, authentication, authorization and storage remain excluded; OQ-001/OQ-008/OQ-009 and Derived RN-023 are not resolved.


## Functional artifacts

[event-interest.feature](event-interest.feature) · [event-interest.yaml](event-interest.yaml)
