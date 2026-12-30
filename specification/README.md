# Specification workspace

Minimal, executable specification tooling for **hierarchical capability composition**, **persistent thematic communities**, **community subscriptions**, **event incorporation** and **future event scheduling** and **social-space creation**. The capability tooling is reused from commit `fde52404b856d43381cebfdda9a23a6dc4260baf` and extended for the community, subscription and event-incorporation slices. Only bounded in-memory domain operations are implemented; no infrastructure or complete application is claimed.

## Artifacts

- [`capabilities.feature`](capabilities.feature): original Gherkin suspension and restoration examples.
- [`capabilities.yaml`](capabilities.yaml): original CEL postcondition for effective-set intersection and preservation of descendant local configuration.
- The authoritative [functional requirements](../requirements/functional.md), [business rules](../requirements/business-rules.md) and [decision](../decisions/003-capability-composition.md) contain native Markdown UID/status metadata. There is no copied requirement baseline.
- [`communities.feature`](communities.feature), [`communities.yaml`](communities.yaml), [`../domain/communities.ts`](../domain/communities.ts) and [`../domain/communities.test.ts`](../domain/communities.test.ts): event-independent create/inspect contracts and derived acceptance tests, traced to RF-001/RF-003 and [DD-001](../decisions/001-event-centric-social.md).
- [`subscriptions.feature`](subscriptions.feature), [`subscriptions.yaml`](subscriptions.yaml), [`../domain/subscriptions.ts`](../domain/subscriptions.ts) and [`../domain/subscriptions.test.ts`](../domain/subscriptions.test.ts): idempotent subscribe/inspect contracts traced to RF-002, RN-003/RN-016/RN-022 and DD-006.
- [`events.feature`](events.feature), [`events.yaml`](events.yaml), [`../domain/events.ts`](../domain/events.ts) and [`../domain/events.test.ts`](../domain/events.test.ts): approved incorporation with actor provenance, traced to RF-004; community state is reused.
- [`scheduling.feature`](scheduling.feature), [`scheduling.yaml`](scheduling.yaml), [`../domain/events.ts`](../domain/events.ts) and [`../domain/scheduling.test.ts`](../domain/scheduling.test.ts): approved RF-010 scheduling contract, preserving RF-004 incorporation behavior and provenance.
- [`social-spaces.feature`](social-spaces.feature), [`social-spaces.yaml`](social-spaces.yaml), [`../domain/social-spaces.ts`](../domain/social-spaces.ts) and [`../domain/social-spaces.test.ts`](../domain/social-spaces.test.ts): RF-012 creation and RF-011 bounded independent records, traced to RF-011/RF-012, RN-004/RN-005/RN-006/RN-007 and DD-002.
- [`strictdoc_config.py`](../strictdoc_config.py): exports the functional requirements, business rules and decisions DD-001/DD-002/DD-003/DD-006, plus twelve DSL sources, using native requirement-to-source range traceability. Everything else is outside the export scope.
- [`requirements.txt`](requirements.txt): pinned direct and transitive dependencies for the tested Linux/Python environment. StrictDoc supplies most dependencies; no additional service is needed.
- [`../domain/capabilities.ts`](../domain/capabilities.ts) and [`../domain/capabilities.test.ts`](../domain/capabilities.test.ts): the bounded implementation and manually derived `node:test` / `node:assert/strict` acceptance/property tests, with navigable `@relation` annotations.
- [`validate.py`](validate.py): official Gherkin parsing, YAML loading, CEL compilation/evaluation (148 positive/negative cases across the six operation slices, including RF-011 independence coverage), trace-range checks, and CEL evaluation of actual Node implementation results. Nonzero exit means failure.

Exact installation, validation and documentation generation commands are in the [root README](../README.md#install-validate-and-generate-specification-documentation).

## Scope and limits

The following capability-specific limits remain unchanged. The separate [community review](#persistent-community-readiness-review) records that slice's contracts and limits.

The two capability Gherkin scenarios describe a grandparent restriction and its reversal. They are syntax-checked, not bound to step implementations; their outcomes are also exercised by manually derived Node domain tests. CEL checks a proposed non-root node transition after an **ancestor-only** change; it does not compute the state. Apply the condition at every edge using the actual parent's effective set. Assume a valid finite hierarchy and a root effective set equal to its configured catalog, as in the reused experiment. Lists have set semantics. Hierarchy shape, concurrent changes and lifecycle policies are not checked.

Four capability UIDs × two source artifacts plus three community UIDs × two source artifacts plus five subscription UIDs × two source artifacts plus one event-incorporation UID × two source artifacts plus one scheduling UID × two source artifacts plus seven social-space UIDs × two source artifacts give 42 native StrictDoc trace relationships, with forward source-range links and requirement backlinks in generated HTML. Each UID resolves directly to its authoritative Markdown document, with no intermediate link table or duplicate excerpts. StrictDoc's Markdown support is experimental. Examples and finite evaluations are not a formal proof, an exhaustive hierarchy test, or evidence of application conformance. The semantic review and remaining coverage gaps are recorded below.

## Capability contract review

**Status:** the bounded TypeScript domain model is provisionally approved by the human request for this iteration; the two operations are implemented and verified as recorded below. OQ-005 remains open and no additional functional semantics are adopted. Initial source review baseline: `276d314e4e4d37a8df4b502d5fb0c981a1e8f184` on `feature/specification-workspace`; implementation starts from `bd8f035`, with tests committed first as `396dbe3`. This branch follows Beyond Codegen Framework v0.2 (provisional). The existing Gherkin and CEL expressions are unchanged.

### Consistency and traceability

| Source | Domain interpretation / contract | Verification derivation |
|---|---|---|
| [RF-014](../requirements/functional.md#rf-014), [DD-003](../decisions/003-capability-composition.md) | [State, invariants and operations](../docs/domain/policies.md#capability-composition--accepted-dd-003): intersection along the complete ancestor path; Suspend rather than destructive cascade | Both Gherkin scenarios, CEL intersection and preservation clauses; SC-004/SC-005 below |
| [RN-009](../requirements/business-rules.md#rn-009) | Inspect and change-selection contracts bound effective sets by every ancestor | Gherkin restriction scenario; CEL first two clauses; path-bound property |
| [RN-012](../requirements/business-rules.md#rn-012) | Only the edited node's configuration changes; descendants retain local intent | Both scenarios; CEL last two clauses; suspension/restoration and frame properties |
| [RN-010](../requirements/business-rules.md#rn-010), [RN-011](../requirements/business-rules.md#rn-011) (supporting) | Local choices remain distinct; edits cannot change sibling selections | Local-omission and sibling cases below; frame property |
| [SC-004/SC-005](../requirements/scenarios.md) | Event restriction/restoration examples and the two Gherkin Community restriction/restoration examples instantiate the same change-selection contract at different depths | Test both immediate-parent and grandparent restrictions |

Findings:

- No contradiction was found between RF-014, RN-009, RN-012, DD-003, the intersection policy and the two Gherkin examples. DD-003's “cannot enable” describes **effective** availability; it does not resolve first-time **configuration** of unavailable capabilities (OQ-005).
- The first two CEL clauses enforce exactly `effective = local ∩ parent_effective`, not merely a subset. The last two enforce set equality of `local` and `local_before`. Together they describe an unchanged descendant after an ancestor edit, **not** the edit target. Names map to `C_before(n)`, `C_after(n)`, `E_after(parent(n))` and `E_after(n)` respectively.
- To assess either Gherkin example, first establish the Community's after-selection, derive its effective set from the Platform, then check Event and Social Space against their actual parents. Supplying the parent's configured set would miss a grandparent restriction. The original seven finite CEL cases do not perform this hierarchy-level composition; the implementation-results check now does.
- Root equality and a valid finite single-parent hierarchy are explicit existing workspace assumptions, not facts checked by CEL. The root catalog formulation agrees with the current policy but catalog definition/lifecycle remains Derived (RN-008). No new catalog semantics are adopted.
- “Availability returns” is conditional on every path selection, not unconditional restoration. No stored suspended status or restoration action is implied. Capability independence in the glossary is a working vocabulary, not a resolution of OQ-005's dependency behavior.

### Derived acceptance tests

These acceptance derivations now have executable cases in [`capabilities.test.ts`](../domain/capabilities.test.ts). Both Gherkin scenario names are retained as Node test names. The Gherkin parser still checks syntax only; no application step implementations or test generator are added.

Use the existing Platform > Community > Event > Social Space hierarchy and capability identities `chat` and `map`. Unless a row says otherwise, every initial configured set is `{chat, map}` and effective sets are derived from that snapshot. For every transition also assert all unedited configured sets and the hierarchy are unchanged.

| Source / case | Action or observation | Expected result |
|---|---|---|
| SC-004; Gherkin “A grandparent restriction suspends a social-space capability” | Community removes `map` | Community, Event and Space effective sets are `{chat}`; Event and Space configured sets remain `{chat, map}`. Platform is unchanged. |
| SC-005; Gherkin “Availability returns without reconfiguring descendants” | From the previous result, Community selects `map` again | Community, Event and Space effective sets return to `{chat, map}` without descendant edits. |
| SC-004/SC-005; immediate-parent variant | Event removes `map`, then selects it again while ancestors allow it | Space suspends, then restores `map`, retaining its selection throughout; Community and Platform are unaffected. |
| RN-009; another blocker remains | Start with Community and Event selecting only `{chat}`, while Space retains `{chat, map}`; Community selects `map` again | Event and Space remain `{chat}` effective because Event still omits `map`; Space retains its suspended selection. |
| RN-009, RN-012; higher blocker remains | Start with Platform `{chat}`, other nodes `{chat, map}`; observe without editing | All non-root nodes have only `chat` effective and retain `map` locally. A locally selected parent capability is not enough. |
| RN-010, RN-012; intentional local removal | While Community blocks `map`, Space deselects its retained `map`; then Community restores `map` | Event restores `map`; Space does not. Preservation does not undo an intentional local edit. |
| RN-009, RN-012; empty sets | Community selects the empty set, then restores `{chat, map}` | Descendants first have empty effective sets, then regain both capabilities with local sets unchanged. Separately, an empty Space local set always yields an empty effective set. |
| RN-011; branch isolation | Given a sibling Space whose local set is `{chat}`, edit the first Space to `{chat}` | Sibling configuration/effectiveness and all ancestors remain unchanged. A subsequent Event restriction must be evaluated separately for both siblings. |
| RF-014, DD-003; root observation | Inspect Platform with `{chat, map}`, and separately with an empty configured catalog | Its effective set equals its configured set in each snapshot; no root catalog mutation is specified by this case. |

### General properties to test

These follow algebraically from the reviewed equations and frame conditions. Executable tests check finite instances, not formal verification or exhaustive results over all hierarchies. They apply to valid finite hierarchies and admissible edits under the [operation preconditions](../docs/domain/policies.md#operation-contracts).

- **Exactness and path bound:** each effective set equals the intersection of root-path selections, hence is contained in every path selection and ancestor effective set. Test a blocked grandparent even when the immediate parent retains the capability locally.
- **Preservation and locality:** an edit changes only its target's configured set; effective sets outside its subtree stay unchanged. Ancestor restrictions affect all relevant branches, not sibling configuration.
- **Monotonicity:** with other configured sets fixed, removing target selections cannot increase any effective set; adding admissible selections cannot decrease any effective set.
- **Conditional round trip:** changing a selection and restoring its original value, with no other changes and with both edits admissible, restores every effective set. This does not claim that runtime activity or deleted data is restored.
- **Idempotence:** replacing a selection by the same set leaves the capability snapshot unchanged; repeated inspection has no effect.
- **Set representation:** reordered or duplicate list entries in the CEL inputs do not change the constraint's result. Domain selections themselves are sets.
- **No spontaneous availability:** restoration never enables a capability omitted anywhere along the node's path. Empty configured sets and complete suspension are valid algebraic boundary cases.

The original seven CEL evaluations still cover successful suspension/restoration, ancestor-bound violation, erased configuration, missing restoration, full suspension and an extra effective capability. Separately, the Node tests now execute the operations, including sibling/root observations and local edits. No finite suite covers every set/hierarchy or proves these properties universally.

### Human decisions and implementation readiness

[OQ-005](../discovery/open-questions.md) directly affects this slice:

1. May a node newly select a capability ineffective at its parent? Preservation of an existing suspended selection is already accepted; acceptance/rejection of a new unavailable selection is not. The partial edit contract deliberately leaves that case undefined.
2. Does modifying the configured root catalog mean temporarily disabling an existing capability or changing catalog membership? What are the admissible identities, initialization/default selections, and effects of permanent catalog removal on retained selections? No catalog-management contract is claimed.
3. What does suspension/reactivation do to ongoing operations, existing contextual data and dependent capabilities? The model covers effective availability only, not those runtime effects.

The current human request provisionally approves the bounded TypeScript model for this implementation iteration (OQ-002 remains open outside its single-parent assumption). Further functional decisions still require human approval. No decision on multi-parent composition is implied. Other open questions about notifications, retention, access, ownership management or proof-of-concept features do not block reviewing the pure composition model. They must be addressed only when an implementation scope includes their behavior.

**Assessment:** the fixed-hierarchy configured/effective-set calculation and admissible selection-change outcomes are now implemented within the provisionally approved scope. General capability configuration remains partial until the relevant OQ-005 choices are approved; runtime use, catalog management, hierarchy mutation, authorization, concurrency and lifecycle remain outside this deliverable. Inputs are required to satisfy the existing preconditions; behavior outside them is not specified or tested. No merge or broader implementation is approved.

### Work and verification record

- Reused the existing domain policy, identifiers, Gherkin and CEL. No dependency, framework, generator or new tooling was added; the existing validator was extended. LSP scope already includes the TypeScript tests. StrictDoc source ranges/integration remain unchanged.
- Tests-first commit `396dbe3`: Node tests and the implementation-results CEL check failed because declaration-only functions had no runtime exports. The implementation and evidence metadata follow in a separate commit. No functional `Status` values were changed.
- `node --test domain/capabilities.test.ts`: **passed**, 11 tests on Node.js 24.16.0. Includes the two Gherkin examples, immediate-parent restriction/restoration, other blockers, intentional local removal, empty sets, siblings, root observation, set semantics, 256 two-capability hierarchy snapshots, and 256 admissible Community-edit cases checking frames, monotonicity, idempotence and conditional round trips. Tests execute natively with Node's TypeScript support.
- `npx --yes --package typescript@5.9.3 tsc --project domain/tsconfig.json`: **passed** for the domain implementation. Node tests are executed, not included in this compiler project; no Node type-package dependency was introduced.
- `.venv/bin/python specification/validate.py`: **passed**, four tests. The new check invokes the actual TypeScript functions in Node, collects 708 unchanged-descendant observations from 452 admissible Community/Event transitions across 64 configured hierarchies, then evaluates each with the unchanged `capabilities.yaml` CEL expression using the existing CEL interpreter. `parent_effective` comes from inspection of the actual after-state parent. The root is fixed to `{chat, map}` in this matrix; newly unavailable selections are excluded by the existing precondition. These are actual results, not manually supplied effective-set fixtures. The seven original positive/negative CEL cases and Gherkin/trace checks also pass.
- `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`: **passed**, 10 protocol tests, now also scanning the new TypeScript test annotations and checking bidirectional requirement navigation.
- `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`: **passed**, HTML generated under `build/specification/html` (ignored output). No browser/editor UI verification or whole-application conformance is claimed.
- `git diff --check`: **passed**. `Implementation` notes record scoped completion and link to this evidence separately from unchanged functional approval statuses. They are requirement-body metadata, not new StrictDoc grammar fields: the initial native-field representation failed export and was corrected without changing the grammar/integration. They do not establish a new framework lifecycle vocabulary or claim that open questions are resolved.
- Framework feedback: a per-edge postcondition is useful but easy to mistake for the edited node's full transition contract. Explicit before/after roles and the unchanged-descendant precondition expose that gap without adding another DSL. No framework change is proposed here.

## Persistent-community readiness review

**Status:** the human-approved bounded in-memory RF-001/RF-003 create/inspect operations are implemented and verified as recorded below. Persistence denotes functional lifecycle independent of events, not technical durability. Branch `feature/persistent-communities` starts at latest fetched `origin/main`, `555d782`. This review follows the current Beyond Codegen Framework v0.2 provisional methodology and RF-014's separation of functional approval, bounded implementation and conformance evidence.

### Accepted behavior and boundaries

- [RF-001](../requirements/functional.md#rf-001), [RF-003](../requirements/functional.md#rf-003) and [DD-001](../decisions/001-event-centric-social.md): thematic communities are persistent and may exist with no events. No minimum event count can be a community-existence precondition.
- The [glossary](../docs/domain/glossary.md) and [persistence boundaries](../docs/domain/conceptual-model.md#persistence-boundaries) distinguish persistent communities from temporary event contexts. [DD-005](../decisions/005-ephemerality.md) does not define a storage mechanism or community CRUD contract.
- [RN-001–003](../requirements/business-rules.md#rn-001) prohibit interpreting an eventless community as an independent social-interaction context. Subscriptions, discovery/notifications and event incorporation remain separate requirements (RF-002, RF-004, RF-009); SC-010 is not an acceptance scenario for this slice alone.
- [OQ-001/OQ-002](../discovery/open-questions.md) remain open: no event deletion order, cancellation semantics, nested events or cross-community membership is adopted. Ownership/access management and defaults (OQ-003, OQ-006, OQ-007; DD-004) must not be decided implicitly by a community-creation operation.

### Approved boundary and acceptance derivation

The human resolved [OQ-012](../discovery/open-questions.md): persistence means **functional lifecycle independent of events**, not storage durability. Proceed with an in-memory domain model. Storage, process-restart durability and infrastructure are excluded; no database, repository abstraction or adapter is approved. This clarification is recorded in [DD-001](../decisions/001-event-centric-social.md#bounded-implementation-clarification).

The [domain contracts](../docs/domain/policies.md#persistent-community-contracts) and [TypeScript model](../domain/communities.ts) define create/inspect transformations with caller-supplied identity and opaque theme. Fresh identity, existing identity and otherwise admissible creation are explicit preconditions, following RF-014's partial-contract convention. No duplicate/missing identity error policy, ownership initialization or theme-validation semantics are adopted.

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
- Derived [`communities.test.ts`](../domain/communities.test.ts) retains all three Gherkin scenario names and adds identity separation and repeated-creation/read-only frame cases. `npm test` now discovers both domain test files through the existing script.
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

## Community-subscription functional review

**Status:** OQ-013 resolved by explicit human approval of idempotence and unique user-community pairs; [DD-006](../decisions/006-independent-user-relations.md#community-subscription-clarification) records the decision. RF-002's bounded subscribe/inspect operations are implemented and verified as recorded below. The initial pause and baseline below are historical, superseded only for this approved clarification. Branch `feature/community-subscriptions` starts from latest fetched `origin/main`, `f489d34`, which merged persistent communities in PR #2. This iteration follows Beyond Codegen Framework v0.2 and the existing scoped-contract, tests-first and evidence conventions. No functional approval is inferred from regression results.

### Functional sources and impact

- [RF-002](../requirements/functional.md#rf-002), [DD-001](../decisions/001-event-centric-social.md), [DD-006](../decisions/006-independent-user-relations.md) and the [accepted many-to-many relationship](../docs/domain/relationships.md): users may subscribe to communities; subscription expresses persistent thematic interest, independently of event interest and participation.
- [RN-003](../requirements/business-rules.md#rn-003), [RN-016](../requirements/business-rules.md#rn-016) and [RN-022](../requirements/business-rules.md#rn-022): subscribing does not require participation and does not itself enable interaction or establish other relations. No event or social-space implementation is needed to represent this relationship.
- [RN-019](../requirements/business-rules.md#rn-019) remains Derived. RF-002 does not specify unsubscribe or its effects; do not adopt either implicitly. RF-009 notifications and OQ-006 access policies remain separate, unimplemented scope.
- Reuse [`CommunityId` and `CommunitySnapshot`](../domain/communities.ts) rather than create another community model. Proposed bounded operations would use opaque caller-supplied user identities and existing community identities, with eligibility external to the contract, following the existing partial-contract convention. This is not authentication, a user registry or an access-policy decision.

### Initial blocking question and proposed continuation (historical)

The accepted sources do not specify the outcome of subscribing an already subscribed user/community pair. Idempotent success, explicit rejection and a partial contract excluding repeats lead to different acceptance criteria. **Human decision required:** select one; none is adopted by this review. A bounded first-subscription contract is an available option, not an assumed approval.

After clarification, continue with Gherkin and YAML + CEL, domain state/contracts, tests-first derivation, implementation and independent conformance checks. Intended deliverables are in-memory subscribe/inspect operations with many-to-many isolation and input/community preservation, using existing tooling and bidirectional relation annotations. These are proposed boundaries pending clarification, not normative specifications. No authentication, user management, notifications, storage, infrastructure, unsubscribe, new dependency or tooling is introduced. No runtime or structured specification change is made while the relevant acceptance criterion is unresolved.

### Approved modeling and acceptance derivation

The human selected idempotent success, not rejection or exclusion of repeats. [Gherkin](subscriptions.feature), [YAML + CEL](subscriptions.yaml) and [domain contracts](../docs/domain/policies.md#community-subscription-contracts) now model subscribe as set union of one pair and inspection as a read-only boolean observation. They reuse the existing community snapshot and preserve community state. Explicit relation ranges link all new DSL/model artifacts to RF-002, RN-003, RN-016, RN-022 and DD-006; DD-006 uses existing native UID metadata and is included in StrictDoc export. No new dependency or tooling is added.

| Structured contract / source | Executable acceptance derivation |
| --- | --- |
| Subscribe without events or participation; RF-002, RN-016/RN-022 | Create an eventless community with the existing operation, subscribe an opaque user, inspect true; input and communities unchanged; projection contains no other relations |
| Repeated subscribe; RF-002, approved DD-006 clarification | Subscribe an existing pair repeatedly; normal return, exactly one pair, entire domain state unchanged, other pairs preserved |
| Many-to-many independence; RF-002/DD-006 | Two users and two communities; three subscribed pairs, fourth false; repeated read-only inspections |
| CEL union, uniqueness and frame clauses | All 16 subsets of a two-user/two-community pair universe, each of four requested pairs, then repeat; assert union, frames, original snapshots and unique pairs |
| Opaque identities and existing community reuse | Equal community themes do not merge identities; delimiter-like user/community strings do not collide |

Gherkin is syntax-checked and manually derived into Node tests, not step-bound. CEL independently checks serialized actual results, with before-state captured before calls, plus deliberately invalid fixtures. No formal proof, account validation, access enforcement, event/participation implementation or notification delivery is claimed.

### Subscription tests-first evidence

- Modeling commit `0fde693` records the approved decision and declaration-only contracts before runtime implementation.
- `npm test` **failed as expected** because the new subscription runtime exports do not yet exist; all 16 previous domain tests passed. Five new Node acceptance/property tests are manually derived from the structured contracts, including the exact repeated-subscription Gherkin scenario name.
- `npm run test:spec` **failed as expected** only on the new actual subscription-results check. All seven previous specification tests, the new Gherkin/name/range checks and all 26 new positive/negative CEL fixtures passed. The new actual-results matrix will evaluate 128 subscribe results (including repeats) and 512 membership observations. No RF-002 conformance is claimed at this tests-first stage.

### Subscription implementation and conformance evidence

- Tests-first commit `f94462e` precedes implementation. `subscribeToCommunity` returns normally with the original snapshot when the pair exists; otherwise it returns a snapshot adding only the requested pair. `inspectSubscription` compares the two opaque identities directly. The existing `CommunitySnapshot` is reused without mutation; no community model is duplicated. Object identity is not part of the functional contract.
- `npm run verify`: **passed**, all **21 Node tests** (16 previous plus five subscription tests), **10 specification tests** (all seven previous plus three subscription tests), and TypeScript 5.9.3 compilation of all three implementation files. Node tests execute natively on Node.js 24.16.0 and are not part of the compiler project, consistent with the existing convention.
- The subscription CEL oracle checks **128 actual subscribe results** and **512 actual membership observations**: all 16 subsets of a two-user/two-community pair universe, each of four requested pairs, followed by a repeat and observations of every pair. Before-states are captured before calls; input preservation is also checked. All **26 positive/negative subscription fixtures** pass, including duplicate pairs, wrong user/community, missing/extra pairs, community mutation and false observations. All previous checks pass unchanged: **51 fixtures and 1,663 actual-result CEL evaluations total**.
- `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`: **passed**, all 10 protocol tests, scanning the new TypeScript/Gherkin/YAML annotations and checking bidirectional navigation to the authoritative Markdown definitions. No LSP implementation change was needed.
- `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`: **passed**, five authoritative Markdown documents and six DSL sources. The initial export failed because DD-006's UID directly below its title was parsed as document metadata; placing UID/Status under `Decision`, matching DD-001/DD-003, fixed export without grammar or tooling changes. A one-off assertion check of the generated HTML verified all 10 new UID-to-source-range links and all 10 source-to-requirement backlinks (five UIDs × two DSL sources). No editor/browser UI verification is claimed.
- `git diff --check`: **passed**. `Implementation` metadata records scoped evidence separately from unchanged Accepted functional statuses. OQ-013 is resolved only by explicit human approval; no other open question is closed.
- These finite checks are not a formal proof or whole-application conformance. Invalid snapshots, missing community identities, registration, authorization, concurrency, unsubscribe, participation/event-interest operations, notifications, storage and restart durability remain outside this contract. RN-003/RN-022 metadata does not claim unimplemented application-level enforcement or converse relation operations. No dependency, tooling, authentication, user management or infrastructure was added; no merge is performed.

### Baseline verification evidence

At `f489d34`, before subscription implementation:

- `npm run verify`: **passed**, all 16 previous Node domain tests, all seven specification tests and the existing TypeScript 5.9.3 typecheck. This includes the previous capability/community positive and negative fixtures and actual-result CEL checks; validator logic and fixtures are unchanged.
- `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`: **passed**, all 10 previous protocol tests.
- After the review/metadata edits, `npm run verify` and all 10 LSP tests passed again. `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization` and `git diff --check` also passed. No dependencies or tooling changed.
- These are regression checks only, not RF-002 acceptance tests or subscription conformance. At that review stage, RF-002's separate `Implementation` metadata recorded the pending state; its functional status remained Accepted. Links to subsequent artifacts and scoped completion metadata were added only when those artifacts and evidence existed, as recorded above.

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

[RF-004](../requirements/functional.md#rf-004) records that approval. The [contracts](../docs/domain/policies.md#event-incorporation-contracts), [code-only TypeScript model](../domain/events.ts), [Gherkin](events.feature) and [CEL](events.yaml) define a partial incorporate transformation reusing `CommunitySnapshot`. A map gives event identity uniqueness; event data retains community ID, description and provenance. Direct map observation suffices; no extra query API, actor hierarchy or managed identities are introduced.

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

## RF-010 v0.3 rejection remediation

Human approval following the [v0.3 audit](../docs/framework-v0.3-conformance-audit.md) extends RF-010 only: `scheduleEvent` now throws a plain `Error` for missing/already scheduled targets, non-safe-integer temporal values, start at/before reference and end at/before start. Rejection preserves the entire input state. The updated RF-010 requirement and scheduling contract are authoritative; this supersedes the historical statements below that scheduling admissibility/rejection is wholly caller-owned. Other requirements and approved exclusions are unchanged. Otherwise valid state and eligibility still have no implemented/verified production guarantor.

The new Node rejection test failed before implementation (missing expected exception). It now exercises 48 rejected calls across both actor kinds, checking every input event/schedule/community and the request interval after each failure. Each temporal argument independently receives fractional, NaN, infinite and just-outside-safe-range values; equality, reversed/past intervals, missing targets and scheduled targets are covered. Existing 40 valid boundary calls retain inclusive safe extremes and one-millisecond spacing. The existing collector additionally checks 15 actual finite rejection calls against the new CEL `reject` constraint, plus 45 corrupted error/frame fixtures. Nonfinite values are tested directly in Node, not lossy JSON. The success CEL constraint and previous valid behavior remain unchanged. Gherkin remains manually derived, not step-bound.

Final `npm run verify`: **passed**, 39 Node tests, 22 specification tests and TypeScript typecheck. The first combined run exposed an invalid Gherkin `Or` keyword; correcting it required no tooling change. This is finite conformance evidence, not formal proof or verification of external eligibility.

## Event-scheduling functional review

**Status:** the human explicitly approved the bounded temporal contract with the clarifications in [RF-010](../requirements/functional.md#rf-010); [OQ-014](../discovery/open-questions.md#oq-014--rf-010-scheduling-semantics) is resolved for this iteration. The bounded operation is implemented and verified below, after modeling and tests-first commits. The initial proposed continuation below is historical; only the approved clarification is normative. Branch `feature/event-scheduling` starts at latest fetched `origin/main`, `2bf9440` (PR #4, RF-004). Framework v0.2 and existing project conventions apply; no framework files are modified. This review is experiment-local progress; the linked requirement and contracts record the approved scope.

### Functional sources and change impact

- [RF-010](../requirements/functional.md#rf-010) accepts future scheduling. [DD-002](../decisions/002-social-space.md) separates occurrence timing from social-space lifetime; it does not define a schedule operation or timestamp contract.
- The [lifecycle model](../docs/domain/lifecycles.md) describes occurrence start/end, but labels state transitions illustrative and leaves rescheduling/cancellation and deletion ordering open. [OQ-001](../discovery/open-questions.md) is not resolved by implementing future scheduling. RF-007 removal, RF-009 notifications and RF-013 pre-event spaces remain separate.
- Reuse the [RF-004 event model](../domain/events.ts) and [incorporation contracts](../docs/domain/policies.md#event-incorporation-contracts): preserve event identity, description, community reference, actor identity/kind, all other events, community state and input snapshots. Actor provenance is not ownership or scheduling authorization. Both actor kinds must retain their existing incorporation behavior.
- [RF-004](../requirements/functional.md#rf-004), [Gherkin](events.feature), [CEL](events.yaml) and [acceptance tests](../domain/events.test.ts) explicitly establish no schedule during incorporation. An extension must not make scheduling mandatory for incorporation or silently alter this contract. The incorporation CEL frame must also preserve any already-scheduled prior events once the model is extended; acceptance and actual-result serialization will need coverage of that case.

### Initial proposed bounded continuation — historical, superseded by approval

Propose a separate pure scheduling transformation on an existing unscheduled event. Use an occurrence interval with integer UTC Unix epoch millisecond instants, an explicit reference instant, `start > reference` and `end > start`. Preserve every non-schedule field, especially original incorporation provenance; do not reinterpret scheduling as incorporation or authorization. Existing identity, valid time values, an unscheduled target and eligibility would be preconditions, following existing partial-contract conventions. Repeat scheduling, rescheduling, cancellation and invalid-input error outcomes would remain unspecified. **All these temporal and operation choices require explicit approval in OQ-014; alternatives remain available.**

After approval, update the authoritative requirement/temporal model and domain contracts together with RF-010 Gherkin and YAML + CEL. Derive executable Node acceptance cases before runtime implementation, then extend the existing validator with independent actual-result CEL checks and positive/negative fixtures. Preserve RF-004 exact-addition/frame tests, adding incorporation-after-scheduling regression coverage. Use existing `@relation` ranges and StrictDoc source links for bidirectional RF-010 traceability, with direct requirement links to contracts, implementation, tests and evidence. Do not add annotations or normative scenarios that imply approval while semantics are unresolved.

Deterministic temporal cases should supply fixed reference instants and exercise the approved future/equality/past and interval boundaries without `Date.now()`, sleeps, ambient local time or elapsed-time assertions. Include both original actor kinds, multiple events/communities, before-snapshot capture and frame checks. Time advancing alone must not trigger background work or mutate state. Exact acceptance criteria await human decisions; no RF-010 test or conformance is claimed at this review stage.

No timers, background jobs, notifications, storage, infrastructure, new dependency or tooling is introduced. No social-space lifecycle, deletion policy, recurring event, time-zone conversion, actor registry or authorization system is selected. No merge is performed.

### Approved modeling and acceptance derivation

The human approved a separate operation on an existing unscheduled event. All instants are JavaScript safe integer UTC epoch milliseconds; `start > reference` and `end > start` apply at scheduling time only. Both interval endpoints are required in this iteration, not for every future event type. Original provenance and all unrelated state are preserved. Invalid inputs remain outside the partial contract. No rescheduling/cancellation or lifecycle behavior is implemented.

[Domain contracts](../docs/domain/policies.md#event-scheduling-contract), [model](../domain/events.ts), [Gherkin](scheduling.feature) and [CEL](scheduling.yaml) are linked bidirectionally to RF-010. The existing model remains shared with RF-004. Existing StrictDoc configuration includes the two additional DSL files; no tooling or dependency is added.

| Structured contract | Executable acceptance derivation |
| --- | --- |
| Schedule retaining identity and provenance | Both actor kinds; exact target interval, original fields, input/community/other-event frames |
| Future/order/safe-integer preconditions | Fixed one-millisecond intervals, negative/zero and safe-integer limits; CEL negative fixtures for equality/past, reversed/zero interval, fractional/unsafe instants |
| No ongoing future invariant | Schedule another event using a later explicit reference after the first interval has ended; preserve the first schedule |
| RF-004 incorporation frame | Incorporate into a snapshot with an already-scheduled event; preserve its complete data and leave the new event unscheduled |
| CEL exact update and frames | Finite actual-result matrix, before-state captured before calling; independent requested values; negative fixtures for changed provenance/other events/communities |

Gherkin is parsed and manually derived into executable Node tests, not step-bound. Invalid temporal fixtures test the CEL admissibility oracle, not runtime rejection: domain operations retain the approved partial contract. No finite matrix is a proof over all safe integers or whole-application conformance.

### Scheduling tests-first evidence

- Modeling commit `b7a268a` precedes executable acceptance tests and runtime implementation.
- `npm test` **failed as expected** because declaration-only `scheduleEvent` has no runtime export; all **26 previous domain tests passed**. Four new tests cover all three Gherkin scenario names, both actor kinds, safe-integer limits, negative/zero instants, exact frames, interval-request alias isolation and 40 deterministic scheduling calls.
- `npm run test:spec` **failed as expected** only on the new scheduling actual-results check. All **13 previous specification tests** and the new Gherkin/range checks and **32 temporal/frame positive-negative fixtures** passed. The fixtures test partial-contract admissibility, not implementation rejection behavior.
- The new actual-results matrix will independently evaluate **40 scheduling results** and **20 incorporation-after-scheduling results** using the respective CEL contracts. Captures preserve full optional schedule data, including the existing RF-004 collector, so serialization cannot hide schedule loss. No conformance is claimed at this tests-first stage.

### Scheduling implementation and conformance evidence

- Tests-first commit `782b1ae` precedes runtime implementation. `scheduleEvent` copies the existing map and adds a copied `{start, end}` interval only to the target, preserving all other event fields and community state. The explicit reference is a call-precondition input, not stored state or a clock source. No runtime validation/rejection policy is introduced; callers must satisfy the approved safe-integer/future/order preconditions.
- `npm run verify`: **passed**, all **30 Node tests** (26 previous plus four scheduling tests), **16 specification tests** (13 previous plus three scheduling tests), and TypeScript 5.9.3 compilation. No previous test was removed; domain tests still execute natively on Node.js 24.16.0 and are not part of the implementation-only compiler project.
- The independent CEL oracle passes **32 new positive/negative fixtures** and **40 actual scheduling results**, covering both original actor kinds, two target identities/communities, and five fixed references (minimum safe integer, negative, zero, ordinary positive, maximum minus two). Each case schedules a second event at an explicit later-or-equal reference near the maximum, preserving the first schedule even when it is no longer future. No system time, sleep, timer or time-zone dependency is used. **20 additional actual incorporation results** preserve both existing schedules and leave the fresh event unscheduled, checked against the unchanged RF-004 CEL contract. Before-state capture and independent request copies prevent mutation from redefining the oracle; Node and collector checks also verify interval-request alias isolation.
- All prior fixture and actual-result checks pass: **107 fixtures and 1,843 actual-result CEL evaluations total**. Negative temporal fixtures establish the oracle's call-admissibility checks, not runtime input rejection. Unsafe/fractional/equal/past inputs are outside the domain operation's partial contract. No assertion requires an existing schedule to remain future as time advances.
- `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`: **passed**, all **10 existing protocol tests**, scanning the new RF-010 TypeScript/test/Gherkin/YAML annotations and checking bidirectional navigation. `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`: **passed**, five authoritative Markdown documents and ten DSL sources, using existing native source-range integration. A one-off standard-library HTML parser assertion verified both native RF-010 source-range links and both source-to-requirement backlinks. Generated output remains ignored; no editor/browser UI verification is claimed. Final `npm run verify`, all 10 LSP tests, StrictDoc export and `git diff --check` passed again after completion metadata edits.
- RF-010 Implementation metadata is updated only after verification, independently of unchanged Accepted functional status. OQ-014 is resolved only by explicit human approval; OQ-001 and broader actor/association/lifecycle questions remain open. No new dependency/tooling, framework modification, storage, infrastructure or merge is introduced.
- Limits: finite acceptance/conformance evidence is not a formal proof or whole-application verification. End times are required only in this bounded slice. Invalid-input outcomes, repeats/rescheduling, cancellation, lifecycle transitions, timers, automatic deletion, notifications, authorization, concurrency, recurring events and time-zone/string conversion remain outside scope. Readonly callers must not mutate returned snapshots; runtime freezing is not promised.

### Review verification evidence

At base `2bf9440`, `npm run verify` **passed**: all **26 existing Node tests**, **13 specification tests** (75 positive/negative CEL fixtures and 1,783 actual-result checks) and TypeScript 5.9.3 compilation. This is regression evidence for the existing four slices only, not RF-010 acceptance or implementation evidence. After review commit `6f78c7e`, `npm run verify` **passed again** with the same 26 Node tests, 13 specification tests and successful typecheck. All **10 existing LSP protocol regression tests** passed using `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`. `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization` **passed** with the unchanged five authoritative documents/eight DSL source files; generated output is ignored. `git diff --check` passed. No editor/browser UI verification, new scheduling acceptance coverage or RF-010 conformance is claimed. Requirement Implementation metadata accurately records the pending state separately from Accepted functional intent.

## Social-space-creation functional review

**Status:** The bounded operation is implemented and verified below. The human approved all three [OQ-015](../discovery/open-questions.md#oq-015--rf-012-social-space-creation-semantics) points and the explicit clarifications recorded in [DD-002](../decisions/002-social-space.md#bounded-rf-012-clarification). Modeling, tests-first derivation and implementation proceed on `feature/social-space-creation-implementation` from latest main `ca706d7`, which merged the review before implementation. The original review branch started at `544d17a`. This is the existing review, not a second analysis. Framework v0.2 and existing scoped-contract/evidence conventions apply; no framework file is modified.

### Functional sources and affected scope

- [RF-012](../requirements/functional.md#rf-012), [RN-004/RN-005/RN-007](../requirements/business-rules.md#rn-004) and [DD-002](../decisions/002-social-space.md): every space references an event and has an identifiable creator; human and automatic creation must be supported. DD-002 includes platform, users and organizers, but leaves detailed permissions, organizer verification and provenance display unresolved.
- [RF-011](../requirements/functional.md#rf-011), RN-006 and DD-002 accept multiple spaces per event. RF-012 must not establish a permanent event-to-space uniqueness restriction. Multiple-space independence is a separate iteration; minimum-space policy remains open in OQ-002.
- Reuse [`EventId`, `EventSnapshot` and existing actor provenance](../domain/events.ts) rather than duplicate event/community models. Existing provenance records opaque identity and `user`/`automated-agent` kind. Mapping platform/organizer creation onto those kinds requires confirmation; no new role, registry, ownership or authorization semantics may be inferred.
- [DD-004](../decisions/004-contextual-ownership.md) and the [relationships](../docs/domain/relationships.md) distinguish creator, owner and organizer. [DD-003](../decisions/003-capability-composition.md) does not make runtime capability initialization part of this bounded creation slice. DD-005 ephemerality and DD-007 optional access do not authorize lifecycle/storage or access defaults here.
- [RF-013](../requirements/functional.md#rf-013), [OQ-001/OQ-003](../discovery/open-questions.md) and the [lifecycle model](../docs/domain/lifecycles.md) leave timing and permissions outside this request. Creation must not silently mean opening, joining, activation or automatic scheduled execution. Original event incorporation provenance is distinct from a new space's creator provenance and must be preserved, including when the creators differ.

### Initial proposed bounded continuation — historical, superseded by approval

Request approval of OQ-015's three choices: minimal caller-supplied space identity/event reference/provenance; reuse of `EventProvenance` for humans and automation; and partial-contract preconditions for valid state, fresh identity, existing event and external eligibility. No name/description, trigger policy or validation/error policy is proposed. Alternative required data or creator classifications need human definition before implementation.

If approved, model a separate pure create transformation using the existing event snapshot plus a space-identity map. Add exactly the requested space with retained creator identity/kind; preserve all existing spaces, complete events (including optional schedules and original provenance), communities and input snapshots. Key by space identity, not event identity; do not require an event to have no spaces. No event schedule is proposed as a prerequisite, and no temporal fields or opening behavior are introduced.

Then specify approved outcomes with Gherkin and YAML + CEL, develop the code-only TypeScript domain model alongside those contracts, derive executable acceptance tests before implementation, and independently check actual results with CEL. Planned cases cover human/automatic provenance, exact association, a space creator distinct from the event actor, complete state/input frames and finite positive/negative oracle fixtures. Preserve existing tests and source-range annotations; link RF-012 and RN-004/RN-005/RN-007 to actual artifacts in both directions once they exist. Add DD-002 to the existing StrictDoc export when normative DSL ranges reference it; no tooling or dependency is needed.

No normative DSL, domain model, acceptance test or implementation is added while these choices await approval. RF-011/RF-013, participation, runtime capabilities, ownership, authorization, temporal lifecycle, triggers, storage and infrastructure are excluded. Existing regression results cannot establish RF-012 conformance or resolve OQ-015.

### Approved modeling and acceptance derivation

The human approved fresh caller-supplied space identity, existing event identity and explicit creator provenance, reusing existing actor identity/kind. Organizers are human users, not a new actor kind. Creator provenance is independent of event incorporation provenance and implies neither ownership nor authority. Valid state, fresh identity, existing event and external eligibility are preconditions. Preserve all prior spaces, complete events and communities. Do not restrict one event to one space. Duplicate identity handling, authorization, ownership, participation, opening and lifecycle remain outside scope; RF-011/RF-013 are separate iterations.

[Contracts](../docs/domain/policies.md#social-space-creation-contract), [TypeScript model](../domain/social-spaces.ts), [Gherkin](social-spaces.feature) and [CEL](social-spaces.yaml) reuse the event snapshot and actor provenance without changing existing operations. Five source UIDs (RF-012, RN-004, RN-005, RN-007, DD-002) trace both DSL files and domain artifacts in both directions. DD-002 uses existing native UID metadata and is included in StrictDoc export; no tooling or dependency is added.

| Structured contract | Executable acceptance derivation |
| --- | --- |
| Human and automatic creation | Retain exact event reference and creator identity/kind using the same operation; creator differs from original event actor |
| Exact addition and all frames | Empty/nonempty space maps, both event references, both actor kinds, scheduled/unscheduled events; preserve full events, communities, prior spaces and inputs |
| No one-space-per-event restriction | Creation with an existing space on the target event preserves the earlier space; no broader RF-011 functionality is claimed |
| Independent opaque provenance | Delimiter-like IDs, identical actor IDs with different kinds, copied request provenance; no role/authority or lifecycle state |
| Independent CEL oracle | Positive/negative fixtures for association, provenance, cardinality and frames; evaluate serialized actual implementation results captured independently before each call |

Gherkin is syntax-checked and manually derived into executable Node tests, not step-bound. Finite tests/CEL checks are not a formal proof or whole-application verification. Invalid-call fixtures check oracle admissibility, not runtime rejection.

### Social-space tests-first evidence

- Modeling commit `4db2c69` records human approval, contracts, Gherkin/CEL and declaration-only TypeScript before implementation.
- `npm test` **failed as expected** on the absent `createSocialSpace` runtime export; all **30 previous Node tests passed**. Five derived acceptance/property tests include the three exact Gherkin scenario names and 160 admissible requests, input/frame checks and provenance-request alias isolation.
- `npm run test:spec` **failed as expected** only on the new actual-result collector's absent runtime export. All **16 previous specification tests**, new Gherkin/name/range checks and **33 positive/negative CEL fixtures passed**. The collector will evaluate 160 actual creations: five prior-space counts × scheduled/unscheduled snapshots × two event references × two creator kinds × two actor IDs × two space IDs. It captures all state before invocation and keeps expected provenance separate from the request argument. No conformance is claimed at this tests-first stage.

### Social-space implementation and conformance evidence

- Tests-first commit `88883ae` precedes runtime implementation. `createSocialSpace` copies the space map and adds exactly the requested event reference and copied provenance, retaining existing event/community snapshots. No new actor model, dependency, tooling or framework change is introduced; `domain/` remains code-only.
- `npm run verify`: **passed**, all **35 Node tests** (30 previous plus five creation tests), **19 specification tests** (16 previous plus three creation tests) and TypeScript 5.9.3 compilation. No previous test was removed or changed except extending the existing trace-range coverage. Node tests execute natively and are not part of the implementation-only compiler project.
- CEL independently checks **160 actual creation results**, using the matrix recorded above, and **33 positive/negative fixtures**. Before-state captures include complete event schedules/provenance, communities and prior spaces. Expected creator provenance is separate from the passed argument; changing that argument after creation checks alias isolation. Oracle negatives cover wrong/missing association, wrong creator identity/kind, nonfresh identity, missing/extra/duplicate spaces, changed prior spaces/events/schedules and changed/removed/added/duplicated communities. Negative invalid-call fixtures test oracle admissibility, not runtime rejection. All previous cases pass unchanged: **140 fixtures and 2,003 actual-result CEL evaluations total**.
- All **10 existing LSP protocol tests passed**, scanning new domain/test/DSL annotations and checking bidirectional navigation. StrictDoc export **passed** with six authoritative Markdown documents and twelve DSL sources. The initial export exposed a redundant blank line in DD-002 after metadata normalization; removing that line fixed parsing without tooling changes. A one-off standard-library HTML parser assertion verified all ten new native source-range links and all ten requirement backlinks (five UIDs × two DSL files). Generated output remains ignored; no editor/browser UI verification is claimed.
- After completion metadata edits, `npm run verify`, all 10 LSP regression tests, StrictDoc export and `git diff --check` **passed again** with the same counts.
- Functional Accepted statuses are unchanged. Implementation metadata is updated only after conformance evidence; OQ-015 is resolved only by explicit human approval. OQ-001/OQ-003 remain open; RF-011/RF-013 are not marked implemented. No merge is performed.
- Limits: finite tests are not a formal proof or whole-application verification. Callers must satisfy valid-state, freshness, existing-event and external-eligibility preconditions. Duplicate identity handling, validation/error outcomes, authorization, organizer roles/verification, ownership, participation, runtime capabilities, opening, lifecycle, automatic triggers, storage and concurrency remain outside this slice. Readonly callers must not mutate snapshots; runtime freezing is not promised. Automatic creation is an explicit automated-actor call, not background execution.

### Review verification evidence

- `npm run verify` at base `544d17a`: **passed**, all **30 existing Node tests**, **16 specification tests** (107 positive/negative CEL fixtures and 1,843 actual-result checks) and TypeScript 5.9.3 compilation. No previous test was removed or changed.
- `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`: **passed**, all **10 existing protocol regression tests**, including bidirectional source navigation checks.
- After review commit `d49b114`, `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`: **passed**, five authoritative Markdown documents and ten unchanged DSL sources. Generated documentation remains ignored. No editor/browser UI verification is claimed.
- After review/metadata edits, `npm run verify` and all 10 LSP protocol tests **passed again** with the same counts. `git diff --check`: **passed**. RF-012 Implementation metadata records the actual pending state; Accepted functional status is unchanged. No RF-012 implementation/conformance is claimed, no question is closed, no dependency/tooling/framework change is made and no merge is performed.

## Independent-social-spaces assessment

**Status:** The human approved [OQ-016](../discovery/open-questions.md#oq-016--rf-011-meaning-of-independent-social-spaces): bounded independence means distinct space identities even with the same event/creator, retention of each association/provenance, and preservation of all existing state during creation. The approved bounded requirement is verified in [independence acceptance verification](#independence-acceptance-verification); runtime behavior is reused unchanged. Branch `feature/independent-social-spaces` starts from latest fetched main `4c5c51a` (PR #7, RF-012 implementation). This assessment reuses the [RF-012 review and conformance evidence](#social-space-creation-functional-review), rather than duplicating its analysis or changing its approved contract. Extended acceptance tests found no implementation insufficiency for the approved bounded interpretation.

### Initial assessment — existing support and evidence

[RF-011](../requirements/functional.md#rf-011), [RN-006](../requirements/business-rules.md#rn-006), [DD-002](../decisions/002-social-space.md) and the [accepted relationships](../docs/domain/relationships.md) allow multiple spaces on an event. DD-002's festival example establishes distinct groupings, not the complete observable meaning of independence. [DD-003](../decisions/003-capability-composition.md) and RN-011 separately address sibling capability selections; they do not require integrating capability state into this slice. No capability, participation, ownership, lifecycle or storage behavior is inferred here.

| RF-011 aspect | Existing artifact / actual evidence | Assessment |
| --- | --- | --- |
| More than one space for one event | [`SocialSpaceSnapshot` / `createSocialSpace`](../domain/social-spaces.ts) key records by space ID, not event ID; no uniqueness check on event reference | Already supported, with no fixed per-event maximum in the contract |
| Distinct space records and provenance | [`social-spaces.feature`](social-spaces.feature), scenario “Creating a space preserves existing social spaces and event data”; matching [executable test](../domain/social-spaces.test.ts) creates two distinct IDs on `concert` | Both coexist with their own exact provenance; original event schedule/provenance remains unchanged |
| Creation does not overwrite prior spaces | Existing [`social-spaces.yaml`](social-spaces.yaml) `create`: exact fresh addition, unique after-identities, preservation of every prior record, complete event/community frames | Sufficient to constrain creation-time non-interference without a second CEL expression |
| Actual bounded conformance | [Existing validator](validate.py), 33 positive/negative space fixtures and 160 actual creations, plus Node frame/request-copy tests | Includes already-populated target events and rejects changed/removed prior records in the oracle; finite evidence, not proof |
| Shared actor ID need not merge spaces | Existing Node case “opaque space identities and same actor identity with distinct kinds retain exact provenance” | Covers same actor ID with different kinds; same complete provenance and longer same-event creation sequences deserve explicit regression coverage |
| Full meaning of independence | No accepted RF-011-specific operation contract beyond the existing RF-012 fields/creation behavior | Requires OQ-016 approval before claiming complete RF-011 conformance |

Independence is not disconnection: spaces still share their event reference. The current model has no edit/delete/open/join operation or full governance state. Existing event incorporation/scheduling APIs return `EventSnapshot`, not a composed social-space operation contract; this assessment does not assert preservation of spaces through arbitrary other APIs. Readonly input obligations remain in force; runtime deep copies/freezing and isolation against arbitrary caller mutation are not promised.

### Initial proposed continuation — historical, superseded by approval

OQ-016 asks whether distinct identity, per-space event reference/provenance and creation-time preservation of all existing state are sufficient for this iteration. This boundary follows already-approved RF-012 outcomes but must not silently become the complete interpretation of RF-011.

After approval, extend the **existing** social-space Gherkin/tests with explicit same-event sequences: same and different creators (including equal complete provenance), both actor kinds, multiple prior spaces on target and other events, and scheduled/unscheduled event data. Check each resulting record by its space ID, capture inputs before every call and preserve all frames. Reuse the unchanged CEL `create` condition for every actual transition and add focused positive/negative fixtures for any missing independence cases; add a new constraint only if approved behavior cannot be expressed by the existing one. Do not invent an update operation just to test hypothetical independence.

Add bounded RF-011/RN-006 source ranges to the reused model/DSL/tests and validator coverage once the acceptance boundary is agreed, with direct requirement links and native StrictDoc backlinks. Existing IDE/source traceability is preserved unchanged in this review. Modify runtime code only if those approved tests expose an insufficiency. No new dependency, tooling, framework or framework-repository change is needed.

The initial pause is superseded only by explicit approval of OQ-016. Duplicate-identity outcomes and all excluded behaviors remain outside this iteration; unrelated open questions remain open.

### Approved contract and acceptance derivation

[DD-002](../decisions/002-social-space.md#bounded-rf-011-clarification), [RF-011](../requirements/functional.md#rf-011) and the existing [creation contract](../docs/domain/policies.md#social-space-creation-contract) now record the approved bounded definition. Reuse the TypeScript model and `createSocialSpace` without changing executable implementation code. Extend the existing Gherkin and YAML/CEL source annotations to RF-011/RN-006, plus model/test ranges and validator trace checks. YAML documents how the unchanged `create` expression captures independence; neither an extra operation nor a redundant second CEL expression is needed.

| Approved behavior | Derived executable acceptance coverage |
| --- | --- |
| Same event and identical complete creator provenance do not merge spaces | Three sequential fresh IDs for each creator kind, exact map entries, every earlier snapshot unchanged |
| Each space retains its own association and provenance | Target and other event spaces; same/different creator IDs and kinds, preserving every prior record |
| Every creation preserves all modeled state | 32 deterministic sequence configurations, four creations each (one other-event seed and three target-event spaces); full input/event/community/prior-space frames captured before every call |
| CEL checks actual results independently | Evaluate all 128 sequence transitions with existing `create`; add focused positive/negative fixtures for equal provenance, longer sequences, coalescing, wrong association and overwritten provenance |

Gherkin remains manually derived into executable tests, not step-bound. Valid state, fresh identity, existing event and external eligibility remain preconditions. This bounded verification claims no independence of participation, capabilities, ownership or lifecycle, nor new validation, authorization, opening, storage, concurrency or arbitrary-caller-mutation behavior. Readonly callers must not mutate returned snapshots. No new dependency, tooling, framework or framework-repository change is introduced.

### Independence acceptance verification

- Specification commit `fffeae1` records explicit OQ-016 approval, accepted contracts, two new Gherkin scenarios and RF-011/RN-006 source ranges before the new executable acceptance cases in `bfb078b`. Runtime code is unchanged; a red implementation phase is neither required nor claimed for already-supported behavior.
- `npm run verify` **passed** with all **38 Node tests** (35 previous plus three RF-011 cases), **21 specification tests** (19 previous plus two independence checks) and TypeScript 5.9.3 compilation. Gherkin/name checks cover all five social-space scenarios. The new Node matrix checks **128 sequential creations** across 32 configurations, and verifies all retained input histories in addition to immediate state frames.
- The independent CEL oracle passes **8 new positive/negative fixtures** and **128 additional actual creation results**, reusing the unchanged `create` expression. Equal complete provenance, different creators/kinds and three same-event spaces pass; coalesced spaces, overwritten prior provenance, moved associations and changed unrelated spaces fail the oracle. The collector snapshots complete state before each call and uses separate request arguments, checking original histories and provenance-copy isolation. All prior checks still pass: **148 CEL fixtures and 2,131 actual-result evaluations total**. Finite tests are not a formal proof.
- All **10 existing LSP protocol regression tests passed**, scanning RF-011/RN-006 model/test/DSL annotations and checking bidirectional requirement navigation. StrictDoc export **passed** using the unchanged configuration: six authoritative Markdown documents and twelve DSL sources. No dependency, tooling or framework change was needed. No editor/browser UI verification is claimed; generated output remains ignored.
- After completion metadata edits, `npm run verify`, all 10 LSP regressions, StrictDoc export and `git diff --check` **passed again** with the same counts. A one-off standard-library HTML parser assertion verified **all 42 native source-range links and all 42 requirement backlinks**, including the four additional RF-011/RN-006 links and their reverse links.
- RF-011/RN-006 Implementation metadata records completion only for the approved bounded creation contract after these actual results. Functional Accepted statuses are unchanged. OQ-016 is resolved by human approval, not tests; other questions remain open. No runtime implementation change, new dependency/tooling/framework, capability/participation/ownership/lifecycle operation or storage behavior is introduced. No merge is performed.

### Assessment verification evidence

- At base `4c5c51a`, `npm run verify` **passed**: all **35 existing Node tests**, **19 specification tests** (140 CEL fixtures and 2,003 actual-result checks) and TypeScript 5.9.3 compilation. This reruns the existing same-event creation/frame evidence; it does not supply an approved complete RF-011 acceptance boundary.
- `tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v`: **passed**, all **10 existing protocol regression tests**, including source-to-requirement and reverse navigation. Existing model/DSL/test annotations are unchanged.
- After assessment commit `c0c00f7`, `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`: **passed**, six authoritative Markdown documents and twelve unchanged DSL sources; generated output remains ignored. No editor/browser UI verification is claimed.
- After assessment/metadata edits, `npm run verify` and all 10 LSP tests **passed again** with the same counts. `git diff --check`: **passed**. No prior tests, runtime code, specification constraints, dependencies, tooling or framework files are changed. Separate Implementation metadata reports only evidenced partial support; functional Accepted statuses remain unchanged. No merge is performed.

## Iterative development

Refine domain models, requirements and these specifications together. Preserve source identifiers and bidirectional traceability when changing behavior. Derive acceptance tests for sufficiently understood scope; resolve relevant ambiguities before implementation. Other open questions need not block unrelated work. Formalize additional invariants only where justified and approved, and revisit affected artifacts when functional behavior changes.
