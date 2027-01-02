# Communities

## Persistent-community readiness review

**Status:** the human-approved bounded in-memory RF-001/RF-003 create/inspect operations are implemented and verified as recorded below. Persistence denotes functional lifecycle independent of events, not technical durability. Branch `feature/persistent-communities` starts at latest fetched `origin/main`, `555d782`. This review follows the current Beyond Codegen Framework v0.2 provisional methodology and RF-014's separation of functional approval, bounded implementation and conformance evidence.

### Accepted behavior and boundaries

- [RF-001](../requirements/functional.md#rf-001), [RF-003](../requirements/functional.md#rf-003) and [DD-001](../decisions/001-event-centric-social.md): thematic communities are persistent and may exist with no events. No minimum event count can be a community-existence precondition.
- The [glossary](../domain/glossary.md) and [persistence boundaries](../domain/conceptual-model.md#persistence-boundaries) distinguish persistent communities from temporary event contexts. [DD-005](../decisions/005-ephemerality.md) does not define a storage mechanism or community CRUD contract.
- [RN-001–003](../requirements/business-rules.md#rn-001) prohibit interpreting an eventless community as an independent social-interaction context. Subscriptions, discovery/notifications and event incorporation remain separate requirements (RF-002, RF-004, RF-009); SC-010 is not an acceptance scenario for this slice alone.
- [OQ-001/OQ-002](../discovery/open-questions.md) remain open: no event deletion order, cancellation semantics, nested events or cross-community membership is adopted. Ownership/access management and defaults (OQ-003, OQ-006, OQ-007; DD-004) must not be decided implicitly by a community-creation operation.

### Approved boundary and acceptance derivation

The human resolved [OQ-012](../discovery/open-questions.md): persistence means **functional lifecycle independent of events**, not storage durability. Proceed with an in-memory domain model. Storage, process-restart durability and infrastructure are excluded; no database, repository abstraction or adapter is approved. This clarification is recorded in [DD-001](../decisions/001-event-centric-social.md#bounded-implementation-clarification).

The [domain contracts](communities.md#persistent-community-contracts) and [TypeScript model](../../implementation/domain/communities.ts) define create/inspect transformations with caller-supplied identity and opaque theme. Fresh identity, existing identity and otherwise admissible creation are explicit preconditions, following RF-014's partial-contract convention. No duplicate/missing identity error policy, ownership initialization or theme-validation semantics are adopted.

| Functional source | Structured behavior / constraint | Executable acceptance derivation |
| --- | --- | --- |
| RF-001, RF-003, DD-001 | Gherkin: create without events; CEL `create`: exactly one fresh identity/theme added | Create in an empty snapshot; inspect its theme; input remains empty |
| RF-001, RF-003, DD-001 | Gherkin: adding a second community preserves the eventless first one; CEL `create` frame | Distinct identities, including equal themes; all existing communities and input preserved |
| RF-001, RF-003, DD-001 | Gherkin: external event context becomes empty; CEL `inspect`: matching theme and unchanged snapshot | Repeated actual inspection before/after changes to a test-only context; no event API or deletion policy implemented |

[`communities.feature`](communities.feature) and [`communities.yaml`](communities.yaml) are the normative bounded structured contracts derived here. CEL serializes map entries as unordered `{id, theme}` lists; create checks freshness, exact size, unique after-identities, requested contents and preservation. Inspect checks state equality and the returned theme at the requested identity. The before-state must be captured before calling the implementation so accidental mutation cannot hide in the evidence.

Reuse the existing Node test runner, validator, npm scripts, StrictDoc source ranges and LSP `@relation` conventions. Gherkin remains manually derived into executable tests, not step-bound. TypeScript remains code-only under `domain/`. An external test context illustrates independence only: it is not implementation evidence for event creation/deletion, event association cardinalities, storage durability or full application behavior.

### Baseline verification evidence

`npm run verify` passed on Node.js 24.16.0 at `555d782`: **11 domain tests**, **4 specification tests** (including the existing seven CEL cases and 708 actual capability-result checks), and TypeScript 5.9.3 typecheck. This is regression evidence for RF-014 only, not RF-001/RF-003 conformance. At that review stage, functional `Status` values remained Accepted and separate `Implementation` notes recorded pending approval. The subsequent human clarification and completion evidence below supersede that pending state. No merge is performed.

### Community tests-first evidence

- Model/specification commit `68ad067` contains declaration-only operation contracts. The human clarification, Gherkin/CEL and traceability precede implementation.
- Derived [`communities.test.ts`](../../implementation/domain/communities.test.ts) retains all three Gherkin scenario names and adds identity separation and repeated-creation/read-only frame cases. `npm test` now discovers both domain test files through the existing script.
- The existing validator now compiles both community CEL constraints, checks 18 positive/negative fixtures, validates Gherkin scenario names and relation ranges, and collects actual Node operation results for 45 creations plus 270 inspections. Negative fixtures cover missing/extra records, erased/changed existing communities, reused/duplicated identities and incorrect observations. No generator or dependency was added.
- Before implementation: `npm test` **failed as expected** on the absent community runtime exports; all 11 existing capability tests passed. `npm run test:spec` likewise **failed as expected** only on the new implementation-results check. The new CEL fixtures/Gherkin checks and all previous specification tests passed. These failures establish test derivation, not conformance.

### Community implementation and conformance evidence

- Tests-first commit `658bfd3` precedes the runtime implementation. `createCommunity` copies the input map and adds the supplied identity/theme; `inspectCommunity` reads an existing identity. No event model, timer, database, repository, adapter, dependency or architectural layer was introduced. Domain files remain code-only.
- `npm run verify`: **passed**, 16 Node tests (all 11 previous capability tests plus five community tests), seven Python specification tests, and TypeScript 5.9.3 compilation of both implementation files. As in RF-014, Node tests execute natively and are not part of the compiler project; no Node typings dependency was added.
- The community CEL checks evaluate **45 actual creation results and 270 actual inspection results**: five initial collection sizes (0–4) × three existing themes × three requested themes, then every resulting identity inspected before/after clearing a separate illustrative event context. Before-states are captured before calls; creation additionally checks input immutability. All 315 actual-result checks and all 18 positive/negative community fixtures pass. The original seven capability fixtures and 708 actual-result checks still pass unchanged: **25 fixtures and 1,023 actual-result CEL evaluations total**.
- This matrix provides finite conformance evidence, not proof over all inputs. External event-context variation demonstrates the community operations' independence, **not** an implemented event deletion/lifecycle or association model. Missing/duplicate identities and validation/authority outcomes remain outside the specified operation preconditions. No claim is made for persistence across process restarts, storage, full governance-node creation, subscriptions, notifications or application behavior.
- `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`: **passed**, 10 protocol tests, including all new domain/test/Gherkin/YAML relations resolving to RF-001/RF-003/DD-001 and reverse requirement references. No LSP server change was needed. No editor UI verification is claimed.
- `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`: **passed** with four authoritative Markdown documents and four DSL sources. DD-001 now uses the same native UID/status convention as DD-003. The six additional community relationships use existing source-range integration; no grammar change was needed. Generated HTML remains ignored.
- `git diff --check`: **passed**. Requirement `Implementation` metadata records scoped implementation and links to this evidence; functional `Status` values remain Accepted. OQ-012 is resolved only by the explicit human clarification. Other open questions remain open; no merge is performed.


## Persistent community contracts

Sources: [RF-001](../requirements/functional.md#rf-001), [RF-003](../requirements/functional.md#rf-003), [DD-001](../decisions/001-event-centric-social.md). [TypeScript model](../../implementation/domain/communities.ts), [Gherkin](communities.feature), [CEL](communities.yaml) and [review/evidence](communities.md#persistent-community-readiness-review).

The human clarification approves an **in-memory domain model**: persistence means community lifecycle independent of events, not technical storage durability. No database, repository abstraction or adapter is introduced.

### State and invariants

A community snapshot maps a caller-supplied identity to opaque thematic information (`theme`). Neither community existence nor inspection requires event references or a positive event count. Event contexts are not owned by this model; changing an external event context does not edit the community snapshot. This is not a new event-removal operation or deletion-order policy.

This bounded thematic projection does not model the full governance node: ownership, capabilities and access remain separate contracts. Identity allocation, naming/validation rules, authorization, ownership initialization, updates/deletion and other invalid-input outcomes are not specified here. The approved v0.3 identity checks below are enforced by the operations, not delegated to callers. Otherwise valid snapshots and creation eligibility remain caller obligations with no implemented/verified production guarantor. Readonly types express the caller's obligation not to mutate a snapshot directly; they are not runtime freezing or storage guarantees.

### Operations

- **Create:** given a valid snapshot, a fresh identity and thematic information for an otherwise admissible creation, return a snapshot with exactly that new community. Preserve every existing identity/theme and leave the input unchanged. The caller establishes eligibility outside this partial contract. No event is required or created; no subscriptions, social interaction or notifications are implied.
- **Inspect:** given a valid snapshot and existing identity, return its thematic information, leaving the snapshot unchanged. Repeated inspection returns the same information absent a community edit, irrespective of external event context.

Map keys provide unique identities. `createCommunity` throws a plain `Error` for a duplicate identity; `inspectCommunity` throws a plain `Error` for a nonexistent identity. Each rejection preserves the entire input state. Identity/theme strings remain opaque, including empty strings. The operations guarantee these identity checks; no full-snapshot validation is implied. No theme uniqueness, normalization, default, generated identity or community expiration rule is introduced. These contracts do not resolve OQ-001–OQ-008 or implement event associations/lifecycles.



## Functional artifacts

[communities.feature](communities.feature) · [communities.yaml](communities.yaml)
