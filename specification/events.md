# Events

## Event-incorporation functional review

**Status:** the human-approved bounded contract with actor provenance is implemented and verified as recorded below. The initial pause/questions are historical, not unresolved blockers for the approved slice. Branch `feature/event-incorporation` starts from latest fetched `origin/main`, `9055980` (PR #3, community subscriptions). This review follows Beyond Codegen Framework v0.2 and the previous iterations' separation of accepted intent, proposed contracts and verification evidence. No framework files are modified.

### Functional sources and affected scope

- [RF-004](../requirements/functional.md#rf-004) and [VP-001](../discovery/vision.md): users or automated agents may import/register events. Neither source defines event data, identity or repeated-incorporation outcomes.
- [DD-001](../decisions/001-event-centric-social.md), [conceptual model](../docs/domain/conceptual-model.md) and [relationships](../docs/domain/relationships.md): communities contain events, but cross-community association is unresolved. Reuse the existing [`CommunityId` / `CommunitySnapshot`](../domain/communities.ts) where applicable rather than duplicate community state.
- [DD-002](../decisions/002-social-space.md), RN-004–007 and [OQ-002](../discovery/open-questions.md): events and social spaces are distinct; the minimum space count is unresolved. Incorporation cannot silently settle whether an event may initially have no spaces.
- [OQ-003](../discovery/open-questions.md) leaves event-registration eligibility unresolved. The existing partial-contract convention could keep eligibility external, but this review does not select permissions or organizer-verification rules. Social-space creator provenance requirements do not automatically require event creator metadata.
- The [glossary](../docs/domain/glossary.md) and [lifecycles](../docs/domain/lifecycles.md) describe scheduled occurrences. RF-010 scheduling is expressly excluded from this iteration; no dates, clock behavior or temporal validation should be inferred. RF-007 removal, RF-009 notifications, RF-011–013 social-space creation and OQ-001 lifecycle details are also outside this implementation request. SC-010 includes notifications and is not an RF-004-only acceptance criterion.

### Initial human decisions required (historical)

The following were **proposals, not approved contracts or acceptance criteria** at the initial review:

1. What minimal event data should incorporation accept? A fresh caller-supplied identity plus opaque descriptive text, with no schedule fields, would follow the existing community projection. Confirm or specify the required fields, including whether event actor provenance must be retained.
2. May the bounded operation incorporate an event into exactly one existing community, without creating or requiring a social space? This would require explicit bounded approval while leaving broader multi-community/nested-event semantics open in OQ-002.
3. May both user and automated-agent callers use the same domain transformation with eligibility as an external precondition, without authorization, organizer verification or actor management? This would leave OQ-003's broader permission policy open.
4. May fresh event identity be a precondition, leaving repeated identity, duplicate real-world occurrence detection and invalid-input outcomes unspecified? Idempotence approved for subscriptions does not establish event-incorporation semantics.

After approval, intended deliverables are Gherkin and YAML + CEL contracts, a code-only TypeScript domain projection, derived executable acceptance tests, implementation and actual-result CEL checks using the existing validator. Proposed frame checks would preserve existing events, communities and input snapshots. Existing relation annotations and requirement/source links should preserve bidirectional IDE navigation. No normative DSL, domain model or runtime change is introduced before the relevant semantics are agreed. No dependency, tooling, storage, authentication, integration or infrastructure is introduced.

### Approved modeling and acceptance derivation

The human explicitly approved fresh caller-supplied event identity, opaque description, one existing community for this iteration, no required/created social space, and the same transformation for users and automated agents with external eligibility. Actor provenance must retain opaque actor identity and kind (`user` or `automated-agent`), without implying ownership or authorization. This single-community projection is not a permanent global multi-community restriction. Repeated incorporation and duplicate-occurrence detection remain unspecified. No scheduling fields are included; RF-010 is separate. OQ-002/OQ-003 record only these bounded clarifications, not global resolution.

[RF-004](../requirements/functional.md#rf-004) records that approval. The [contracts](events.md#event-incorporation-contracts), [code-only TypeScript model](../domain/events.ts), [Gherkin](events.feature) and [CEL](events.yaml) define a partial incorporate transformation reusing `CommunitySnapshot`. A map gives event identity uniqueness; event data retains community ID, description and provenance. Direct map observation suffices; no extra query API, actor hierarchy or managed identities are introduced.

| Structured contract | Executable acceptance derivation |
| --- | --- |
| User incorporation without social space | Existing eventless community, fresh event, exact user provenance and description; input/community frames; projection has no extra state |
| Automated-agent incorporation using the same operation | Same case with automated-agent provenance; neither actor kind establishes ownership/authorization |
| Preserve existing event data | Incorporate into a second community; retain every existing description, association and provenance, and earlier snapshots |
| CEL exact addition, identity and frame clauses | Finite matrix across existing collection sizes, both communities, both actor kinds, opaque descriptions and actor IDs; capture before calling and check actual results independently |

Only RF-004 is a normative trace target for this new slice; related sources remain context rather than claims of other implemented requirements. Existing `@relation` ranges, StrictDoc configuration and LSP scanning provide bidirectional navigation without new tooling. Gherkin remains manually derived into executable tests, not step-bound. Finite tests and CEL evaluations are evidence, not proof over every input or whole-application conformance.

### Event tests-first evidence

- Modeling commit `86940ed` records approved behavior, declaration-only TypeScript contracts, Gherkin and CEL before implementation.
- Five manually derived Node acceptance/property tests retain all three Gherkin scenario names, check exact provenance for each actor kind, all frames across 120 admissible requests, and opaque identities with equal descriptions.
- `npm test` **failed as expected** because `incorporateEvent` has no runtime export yet. All 21 previous tests passed. `npm run test:spec` **failed as expected** only on the new event actual-results check; all 10 previous specification tests, the new Gherkin/name/range checks and all 24 event CEL positive/negative fixtures passed.
- The event matrix will evaluate 120 actual results: five existing event counts (0–4) × two communities × two actor kinds × three descriptions × two actor identities. Before-state is captured before invocation; input immutability is checked separately. No event conformance is claimed at this tests-first stage.

### Event implementation and conformance evidence

- Tests-first commit `c81bc30` precedes runtime implementation. `incorporateEvent` copies the existing event map, adds exactly the requested event with copied actor provenance, and preserves the existing community snapshot. Fresh identity, existing community, valid state and eligibility are preconditions, not implemented validation/rejection policies. No extra API, dependency, infrastructure or framework change was needed; `domain/` remains code-only.
- `npm run verify`: **passed**, all **26 Node tests** (21 previous plus five event tests), **13 specification tests** (10 previous plus three event tests), and TypeScript 5.9.3 compilation of all four implementation files. Node tests execute natively on Node.js 24.16.0 and are not in the compiler project, following existing conventions.
- CEL independently checks **120 actual incorporation results** over the matrix above. All community and prior event data is captured before invocation; requested provenance is kept separate from the object passed into the implementation so accidental mutation cannot redefine the oracle. Input snapshot preservation is checked separately. All **24 positive/negative event fixtures** pass, covering omitted/extra events, reused/duplicated IDs, wrong description/community/actor identity/kind, changed prior event fields, missing target community and community mutations. All previous checks pass unchanged: **75 CEL fixtures and 1,783 actual-result evaluations total**.
- `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`: **passed**, all 10 protocol tests, including the new TypeScript/test/Gherkin/YAML relation annotations resolving to RF-004 and reverse requirement references. The initial run exposed a bare RF-004 mention before the YAML annotation that confused the existing test's occurrence-based cursor selection; removing that redundant header mention fixed the test without changing LSP tooling. No editor UI verification is claimed.
- `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`: **passed**, five authoritative Markdown documents and eight DSL sources. A one-off standard-library HTML parser assertion verified both native RF-004 source-range links and both requirement backlinks. Generated output remains ignored; no browser UI verification is claimed.
- `git diff --check`: **passed**. No new dependencies, frameworks or tooling were added; only existing validator/configuration coverage was extended.
- Functional `Status` remains Accepted; the separate RF-004 Implementation metadata is updated only after this verification evidence. OQ-002/OQ-003 record iteration-local human clarification, not full resolution. No merge is performed.
- Limits: these finite checks are not a formal proof or whole-application conformance. Invalid state, invalid/missing identity outcomes, repeated incorporation, real-world duplicate detection, concurrency, global multi-community/nested-event policy, full governance, ownership/authorization, actor management, discovery, notifications, social-space/interest/participation operations, event lifecycle, storage, restart durability and external integrations remain unimplemented or unspecified. No scheduling fields or clock behavior are present; RF-010 remains a separate iteration. Provenance alone does not grant authority.

### Baseline verification evidence

At base `9055980`, `npm run verify` **passed**: all **21 Node domain tests**, all **10 specification tests**, and TypeScript 5.9.3 compilation. The unchanged validator includes 51 positive/negative CEL fixture cases and 1,663 actual implementation-result evaluations for the previous capability, community and subscription slices. These are regression results only: no RF-004 acceptance test, event implementation or event CEL conformance is claimed. RF-004's functional status remains Accepted; its separate Implementation metadata records the pause. No open question is closed and no merge is performed.


## v0.3 identity-rejection remediation

The human-approved continuation of the [audit](../docs/framework-v0.3-conformance-audit.md) adds only explicit identity rejection to the existing bounded contracts. The authoritative requirements and `docs/domain/policies.md` now distinguish operation-enforced checks from remaining caller obligations. These current contracts supersede historical statements below that the corresponding identity-error policies were unspecified; the audit remains a record of its original baseline. Rejections throw plain `Error` and preserve entire input state. CEL rejection predicates check error and complete modeled-state frames; actual rejection and complete input preservation are independently exercised in Node, not inferred from negative predicate fixtures. No whole-snapshot validator, authorization, error hierarchy or new dependency is introduced.

- **Communities (RF-001/RF-003):** duplicate create and missing inspect rejection; opaque/empty identities and themes, empty/populated snapshots, and no replacement of old themes. The added Node test failed before enforcement (missing expected exception). Existing valid create/inspect matrices remain unchanged. Otherwise valid snapshots and creation eligibility remain unverified caller obligations.

- **Subscriptions (RF-002, RN-003/RN-016/RN-022):** both operations reject nonexistent communities in empty/populated snapshots; absent pairs in existing communities return false, and repeated subscribe still succeeds unchanged. Empty opaque identities remain valid. Node rejection tests failed before enforcement; complete communities/pairs are captured before every rejected call. RN-003/RN-022 metadata is Partial for broader unimplemented application behavior; RF-002/RN-016 remain verified for their bounded scope. Snapshot validity and eligibility remain unverified caller obligations.

- **Event incorporation (RF-004):** duplicate IDs, nonexistent communities and their combination reject without changing complete community/event data, prior schedules or request provenance. Empty opaque IDs/descriptions remain valid; both actor kinds and empty/populated snapshots are covered. The new Node test failed before enforcement. Real-world duplicate-occurrence detection, other snapshot validity, actor-kind runtime validation and eligibility remain outside these enforced checks.

- **Social spaces (RF-011/RF-012, RN-004–007):** duplicate space IDs, nonexistent events and combined violations reject without changing all spaces, complete scheduled/unscheduled events, communities or request provenance. Empty/populated snapshots, empty opaque space/actor IDs and both actor kinds are covered; equal event/creator with a fresh ID remains accepted. Node rejection tests failed before enforcement. Metadata now records enforced identity checks separately from unverified otherwise-valid-state, actor-kind and eligibility obligations. No lifecycle/participation/capability independence is added.

- **Capabilities (RF-014, RN-009–012):** inspection and selection change reject nonexistent targets; Node tests capture complete parent/configured hierarchy and request sets, including empty/suspended selections, opaque IDs and empty/root-only/populated snapshots. The new test initially exposed a TypeError rather than the required plain Error. Existing root observation, set semantics, admissible idempotent edits and suspension/restoration matrices remain unchanged. RN-010/RN-011 now also have explicit bidirectional DSL range links. Hierarchy validity, authority/lifecycle eligibility and edit admissibility are still unverified caller obligations. No cycle/parent validator, root catalog policy or OQ-005 rejection semantics were added.

**Completion/regressions:** `npm run verify` passed after each functional slice; final baseline is **44 Node tests, 27 specification tests and TypeScript 5.9.3 typecheck**. All **10 LSP protocol tests** passed; StrictDoc export passed (six authoritative documents, twelve DSL sources). A one-off standard-library HTML check verified all **46 native requirement-to-source range links and 46 source-to-requirement backlinks**, including new RN-010/RN-011 ranges. Both existing Python environments passed `pip check`; `git diff --check` passed. No editor/browser UI verification or formal proof is claimed.

**Remaining limits:** otherwise valid snapshots (including reference integrity, unique subscription pairs and a finite acyclic single-root capability hierarchy), runtime actor-kind/input shapes, external eligibility/authority/lifecycle permission and capability edit admissibility are still assumed, not guaranteed by a verified production caller. Readonly callers must not mutate shared snapshots directly; runtime freezing/concurrency protection is not provided. OQ-005, broader lifecycle/ownership/access behavior, storage durability, real-world occurrence deduplication and cross-projection composition remain outside these approvals. All nine existing operations now enforce their approved identity rejection checks (and RF-010 temporal checks); this does not establish a total validator. No remaining ambiguity blocks the approved rejection semantics; any expansion of these exclusions requires human approval.


## Event incorporation contracts

Source: [RF-004 and its explicitly human-approved bounded clarification](../requirements/functional.md#rf-004). [TypeScript model](../domain/events.ts), [Gherkin](events.feature), [CEL](events.yaml), [acceptance tests](../domain/events.test.ts) and [review/evidence](events.md#event-incorporation-functional-review).

### State and preconditions

An in-memory event snapshot contains the existing `CommunitySnapshot` and a map from opaque caller-supplied event identity to `{communityId, description, provenance: {actorId, kind}}`. Description and actor identity are opaque strings. Actor kind is `user` or `automated-agent`; this is provenance only, not ownership, authorization or an actor registry. No user/agent class hierarchy is needed.

Valid snapshots have unique event identities and existing community references. Incorporation itself guarantees fresh event identity and target-community existence by rejecting duplicate event identities or nonexistent communities with a plain `Error`, preserving the entire input state. Otherwise valid snapshots, the actor-kind domain and eligibility remain caller obligations with no implemented/verified production guarantor. Eligibility is external, using the same transformation for both actor kinds. Readonly types express callers' obligation not to mutate state; runtime freezing is not promised. Other validation/invalid-input outcomes, real-world duplicate-occurrence detection and concurrency remain unspecified. Empty/opaque identity and description strings are not rejected. Reusing an event identity is rejected regardless of whether its old data matches the request.

### Incorporate

Given a valid before-snapshot, fresh event ID, existing community ID, opaque description and actor provenance, return a snapshot containing exactly the requested new event. Preserve every existing event (including description, community reference and provenance), all community identities/themes and the input snapshot. Only the requested event is added. Direct reading of the event map observes its data; no separate discovery/query feature is introduced.

One existing community is referenced per event in this iteration's projection, not a permanent global multi-community restriction. No social space is required or created; this bounded human approval does not resolve broader OQ-002 association/nesting/minimum-space policy. No ownership or authorization is established by provenance. Incorporation establishes no schedule, clock, lifecycle/deletion, notifications, subscriptions, event interest, participation, storage, authentication, actor management or external integration. Existing events' optional schedules are preserved as part of their data. RF-010 adds the separate operation below; OQ-003's broader permission policy remains open.



## Completed-event removal contract

Source: [RF-007 and approved bounded clarification](../requirements/functional.md#rf-007), [RN-023](../requirements/business-rules.md#rn-023), [OQ-001](../discovery/open-questions.md#oq-001). [Operation](../domain/event-removal.ts), [acceptance tests](../domain/event-removal.test.ts), [Gherkin](event-removal.feature) and [CEL](event-removal.yaml).

`removeCompletedEvent(before, id, referenceTime)` is explicitly invoked by a caller. The target must exist and have an RF-010 schedule; the reference must be a JavaScript safe integer UTC epoch millisecond and satisfy `referenceTime >= schedule.end`. No associated social-space record may reference the event. Missing/unscheduled targets, invalid reference values, early references and associated spaces throw plain `Error` before changing state. Rejections preserve the entire input.

Success removes exactly the event and its associated interest pairs. It preserves communities, subscriptions, unrelated events and schedules, spaces (none may reference the removed event), any additionally supplied individual history and all other unrelated state. Input snapshots remain unchanged. The generic snapshot transformation requires the event-interest and social-space projections so it can remove interests and guard references; unrelated supplied properties are preserved. This is a bounded in-memory operation, not a full state validator. No space cascade, timers, system clock, automatic lifecycle management, persistence or dependency is introduced. RF-008 and RF-016 remain separate iterations; OQ-001 remains open outside this approved ordering/eligibility boundary.

### RF-007 executable conformance evidence

The shared Python/CEL/Node runner invokes `removeCompletedEvent` itself. Each test case supplies only input and expected contract selector; Node captures the complete input before and after, returned snapshot, and actual exception, and CEL evaluates those observations. The older `test_contract_and_scenarios` uses hand-built predicate examples and is synthetic-only; it is not counted as executable conformance. RF-007 is registered as requiring executable evidence, and `npm run test:spec` fails if that evidence has not run successfully.

The actual implementation is checked across **10 cases**: removal at the inclusive end and at maximum safe-integer reference; missing and unscheduled targets; early, fractional, unsafe, NaN and infinite references; and an associated social space. All pass CEL against actual execution. Independent mutations were each detected by executable CEL: omit target deletion, allow early removal, and mutate the original input. The original implementation was restored after each experiment. Existing Node acceptance tests additionally check rejection/input preservation.

The language-independent path is `test_event_removal.py` → `validation/executable.py` → `domain/event-removal.conformance.ts` → JSON stdout → Python CEL. Typed `domain/event-removal.cases.ts` is shared by the adapter and `domain/event-removal.test.ts`; no case inputs or expected outcomes are duplicated in Python. `domain/tsconfig.json` typechecks both new TypeScript files. The shared Python runner is **47 lines**, its stdout subprocess helper adds **10 lines**, and its registration-gate test is **9 lines**; the RF-007 typed adapter is **67 lines** and shared typed case definitions are **65 lines**. No JSON file is written.

Limits: only RF-007 uses executable conformance; the operation-specific adapter remains responsible for correctly projecting snapshots into the established CEL state shape. The runner checks that projected input frames, return and exception agree with independently captured top-level observations, but adapter logic itself is not formally verified. Finite cases are not a proof, full-snapshot validator, or assurance about unmodeled properties. JSON serialization cannot represent NaN/Infinity as numbers; the adapter maps them to explicit string sentinels for the CEL invalid-integer boundary while invoking the operation with the actual JavaScript values. OQ-001 remains open outside RF-007's approved boundary.

## Functional artifacts

[events.feature](events.feature) · [events.yaml](events.yaml) · [event-removal.feature](event-removal.feature) · [event-removal.yaml](event-removal.yaml)
