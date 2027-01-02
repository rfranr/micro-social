# Subscriptions

## Community-subscription functional review

**Status:** OQ-013 resolved by explicit human approval of idempotence and unique user-community pairs; [DD-006](../decisions/006-independent-user-relations.md#community-subscription-clarification) records the decision. RF-002's bounded subscribe/inspect operations are implemented and verified as recorded below. The initial pause and baseline below are historical, superseded only for this approved clarification. Branch `feature/community-subscriptions` starts from latest fetched `origin/main`, `f489d34`, which merged persistent communities in PR #2. This iteration follows Beyond Codegen Framework v0.2 and the existing scoped-contract, tests-first and evidence conventions. No functional approval is inferred from regression results.

### Functional sources and impact

- [RF-002](../requirements/functional.md#rf-002), [DD-001](../decisions/001-event-centric-social.md), [DD-006](../decisions/006-independent-user-relations.md) and the [accepted many-to-many relationship](../domain/relationships.md): users may subscribe to communities; subscription expresses persistent thematic interest, independently of event interest and participation.
- [RN-003](../requirements/business-rules.md#rn-003), [RN-016](../requirements/business-rules.md#rn-016) and [RN-022](../requirements/business-rules.md#rn-022): subscribing does not require participation and does not itself enable interaction or establish other relations. No event or social-space implementation is needed to represent this relationship.
- [RN-019](../requirements/business-rules.md#rn-019) remains Derived. RF-002 does not specify unsubscribe or its effects; do not adopt either implicitly. RF-009 notifications and OQ-006 access policies remain separate, unimplemented scope.
- Reuse [`CommunityId` and `CommunitySnapshot`](../../implementation/domain/communities.ts) rather than create another community model. Proposed bounded operations would use opaque caller-supplied user identities and existing community identities, with eligibility external to the contract, following the existing partial-contract convention. This is not authentication, a user registry or an access-policy decision.

### Initial blocking question and proposed continuation (historical)

The accepted sources do not specify the outcome of subscribing an already subscribed user/community pair. Idempotent success, explicit rejection and a partial contract excluding repeats lead to different acceptance criteria. **Human decision required:** select one; none is adopted by this review. A bounded first-subscription contract is an available option, not an assumed approval.

After clarification, continue with Gherkin and YAML + CEL, domain state/contracts, tests-first derivation, implementation and independent conformance checks. Intended deliverables are in-memory subscribe/inspect operations with many-to-many isolation and input/community preservation, using existing tooling and bidirectional relation annotations. These are proposed boundaries pending clarification, not normative specifications. No authentication, user management, notifications, storage, infrastructure, unsubscribe, new dependency or tooling is introduced. No runtime or structured specification change is made while the relevant acceptance criterion is unresolved.

### Approved modeling and acceptance derivation

The human selected idempotent success, not rejection or exclusion of repeats. [Gherkin](subscriptions.feature), [YAML + CEL](subscriptions.yaml) and [domain contracts](subscriptions.md#community-subscription-contracts) now model subscribe as set union of one pair and inspection as a read-only boolean observation. They reuse the existing community snapshot and preserve community state. Explicit relation ranges link all new DSL/model artifacts to RF-002, RN-003, RN-016, RN-022 and DD-006; DD-006 uses existing native UID metadata and is included in StrictDoc export. No new dependency or tooling is added.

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


## Community subscription contracts

Sources: [RF-002](../requirements/functional.md#rf-002), [RN-003](../requirements/business-rules.md#rn-003), [RN-016](../requirements/business-rules.md#rn-016), [RN-022](../requirements/business-rules.md#rn-022), [DD-006](../decisions/006-independent-user-relations.md#community-subscription-clarification). [TypeScript model](../../implementation/domain/subscriptions.ts), [Gherkin](subscriptions.feature), [CEL](subscriptions.yaml), [acceptance tests](../../implementation/domain/subscriptions.test.ts), [review/evidence](subscriptions.md#community-subscription-functional-review).

The explicitly approved clarification makes subscription idempotent and each user-community pair unique. Use an in-memory projection containing the **existing `CommunitySnapshot`** and a collection of `{userId, communityId}` pairs with set semantics. User identities are opaque caller-supplied strings, not managed users. No separate subscription identity, timestamp, status, event reference or participant record is needed. Community themes do not determine subscription identity.

### State and operation contracts

Valid snapshots contain at most one subscription per pair, each referring to an existing community. Readonly types express an input obligation, not runtime freezing. Both operations guarantee requested-community existence checks: a nonexistent community throws a plain `Error` and preserves the entire input state. Valid snapshots (including unique pairs and valid existing references) and eligibility remain external caller obligations without an implemented/verified production guarantor. Other invalid-input outcomes, authorization and concurrent changes remain unspecified. User/community identities remain opaque, including empty strings; no user registry or general validation is introduced.

- **Subscribe:** given a valid before-snapshot, user identity and existing community identity for an otherwise admissible request, return a snapshot whose subscriptions equal the previous set union that pair. Preserve every community and every other pair; leave the input unchanged. If already present, succeed with no domain-state change and no duplicate. Success is normal return, not a new API response/error convention. Object allocation/identity is not prescribed.
- **Inspect:** given a valid snapshot, user identity and existing community identity, return whether that pair is present. Both present and absent results are specified; no domain state changes. No user registration is required or inferred.

Many users may subscribe to one community and a user may subscribe to many communities independently. No event or participation precondition is added. Neither operation creates participation, event interest, interaction authority or notifications. Their absence in this bounded projection does not constitute application-level enforcement of RN-003 or implementations of event/participation operations. No unsubscribe, account management, authentication, access policy, storage, restart durability or infrastructure is introduced. RN-019 remains Derived; OQ-006/OQ-008 remain unresolved outside this slice.



## Functional artifacts

[subscriptions.feature](subscriptions.feature) · [subscriptions.yaml](subscriptions.yaml)
