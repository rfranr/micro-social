# micro-social

An event-centric social platform for ephemeral communities, developed through top-down functional definition, traceable structured specification, domain modeling and verification (including formal methods where justified).

## Functional analysis baseline — v1.0 (2026-12-30)

Micro-social organizes temporary social interaction around events, while persistent thematic communities support event discovery and subscriptions. The first intended proof of concept is an indie music community; the same domain should support other contexts, such as live discussion of a film.

This repository contains domain analysis and bounded in-memory TypeScript implementations for capability composition, persistent thematic communities, community subscriptions, event interest/following, event incorporation, future scheduling, social-space creation, hierarchical ownership and local invitation-only access, not a complete application. The baseline records accepted human decisions separately from proposals and unresolved questions.

## Reading order

1. [Product vision](discovery/vision.md), [scope](discovery/scope.md), and [principles](discovery/design-principles.md)
2. [Glossary](docs/domain/glossary.md), [conceptual model](docs/domain/conceptual-model.md), [relationships](docs/domain/relationships.md), [lifecycles](docs/domain/lifecycles.md), and [policies](docs/domain/policies.md)
3. [Functional requirements](requirements/functional.md), [business rules](requirements/business-rules.md), and [candidate scenarios](requirements/scenarios.md)
4. [Domain decision records](decisions/README.md) and [open questions](discovery/open-questions.md)
5. [Structured specification and verification](specification/README.md)

## Engineering workflow

Micro-social is [Experiment 001](https://github.com/rfranr/beyond-codegen-framework/tree/main/experiments/001-social-microcommunities) of the Beyond Codegen Framework (v0.3 provisional; RF-018 iteration: `e10478a825399b9065e678391fb61d2d95aab101`, following `templates/functional-iteration.md`).

Functional definition is the starting point. Domain modeling and structured specification (DSL or equivalent) evolve together, with explicit bidirectional traceability to functional requirements. Derive test specifications from the structured representation; formal specifications are optional where justified. Modeling and verification may reveal questions that require revisiting the functional definition.

These are iterative, mutually informing activities, not sequential project-wide phases. Work can proceed on sufficiently understood functional scope while other questions remain open. Implementation requires sufficiently modeled behavior and agreed acceptance criteria for the scope being implemented, not completion of every question across the project. Verify conformance continuously and return to the functional definition when adding, modifying or removing functionality. The exact readiness criteria remain experimental and require human agreement.

Only accepted decisions are normative. Proposed rules and examples require human approval before becoming normative. Do not select architecture, technology, storage models or a DSL merely to fill a gap. Preserve identifiers when revising requirements; record changed decisions explicitly.

The [specification workspace](specification/README.md) uses Gherkin and YAML + CEL for bounded capability-composition, persistent-community, subscription, event-incorporation, scheduling, social-space, access and participation slices, with StrictDoc traceability. This is specification tooling, not a selection of application architecture or runtime.

The [capability domain state and operation contracts](docs/domain/policies.md#capability-composition--accepted-dd-003) and [consistency review, acceptance derivations and readiness assessment](specification/README.md#capability-contract-review) have a provisionally approved bounded TypeScript model and implementation. OQ-005 remains open; no merge is approved.

The [persistent-community contracts](docs/domain/policies.md#persistent-community-contracts) implement RF-001/RF-003 as create/inspect transformations independent of event existence. Persistence means functional lifecycle, not storage or restart durability. See the [acceptance derivations and verification evidence](specification/README.md#persistent-community-readiness-review).

The [subscription contracts](docs/domain/policies.md#community-subscription-contracts) implement RF-002 as idempotent subscribe and read-only membership inspection, reusing the existing community model. Each user-community pair has at most one subscription. See [acceptance derivations and conformance evidence](specification/README.md#community-subscription-functional-review). No authentication, user management, notifications, unsubscribe, storage or infrastructure is introduced.

The [event-incorporation contract](docs/domain/policies.md#event-incorporation-contracts) implements RF-004 as an in-memory transformation reusing community state and retaining actor identity/kind for users and automated agents. Provenance is not ownership or authorization. One community per event is an iteration-local projection, not a global association restriction. No social space or schedule is required/created; RF-010 remains separate. See [acceptance derivations and conformance evidence](specification/README.md#event-incorporation-functional-review).

The [scheduling contract](docs/domain/policies.md#event-scheduling-contract) implements RF-010 as a separate pure transformation on an unscheduled RF-004 event. Safe-integer UTC epoch millisecond start/end/reference instants and strict future/order comparisons are call preconditions, not runtime validation or ongoing time-dependent invariants. Scheduling preserves original actor provenance and unrelated state; incorporation remains unchanged. End times are required only for this iteration. See [acceptance derivations and conformance evidence](specification/README.md#scheduling-implementation-and-conformance-evidence). No system-clock reads, rescheduling, cancellation, lifecycle transitions, timers or automatic deletion are introduced.

The [social-space creation contract](docs/domain/policies.md#social-space-creation-contract) implements RF-012 with fresh space identity, existing event reference and explicit independent creator provenance, reusing existing event/actor models. Human and automated actors use the same operation; provenance confers neither ownership nor authority. Existing spaces, complete events and communities are preserved without a one-space-per-event restriction. See [acceptance derivations and conformance evidence](specification/README.md#social-space-implementation-and-conformance-evidence). Automatic creation is an explicit automated-actor call, not a trigger or scheduler. The same operation also satisfies [RF-011's approved bounded independence](specification/README.md#independence-acceptance-verification): distinct space identities even with equal event/creator data, per-space association/provenance, and preservation of prior state during creation. Independence of participation, capabilities, ownership and lifecycle remains for future iterations; RF-013, authorization, opening and storage remain separate.

The [event-interest contract](docs/domain/policies.md#event-interest-contract) implements RF-005/RF-017 as one independent add/inspect relation, reusing event and user identities. See [approval and conformance evidence](specification/README.md#event-interest-implementation-and-conformance-evidence) for explicit idempotence, unique pairs, missing-event rejection, preservation guarantees and caller obligations. Notifications, interest removal and deletion effects remain excluded.

The [RF-006 participation contract](docs/domain/policies.md#social-space-participation-and-contextual-capability-use) implements explicit unique user-space participation, eligible join/leave and a generic contextual capability-use guard requiring participation, current access and effective capability. It preserves independent subscription/event-interest relations, applies no owner bypass, and rechecks access after revocation. Concrete capabilities, automation, storage and lifecycle automation remain excluded; see [conformance evidence/limits](specification/README.md#rf-006-participation-conformance).

The [ownership contract](docs/domain/policies.md#bounded-ownership-contract) implements RF-015 with explicit composite `(kind, actorId)` owners, inherited authority over the existing governance hierarchy and an owner-aware local capability edit. Direct and inherited owners have equal local authority; non-owners and missing targets receive plain `Error` without state changes. Creator provenance assigns no ownership, and ancestor capability restrictions still apply. See [approval](docs/hierarchical-ownership-review.md#human-approved-continuation) and [conformance evidence/limits](specification/README.md#ownership-implementation-and-conformance-evidence). Owner management, authentication and application-wide authorization remain excluded; OQ-005 and remaining OQ-007 questions stay open.

The [restricted-access contract](docs/domain/policies.md#restricted-access-contract) implements RF-018/RN-026 as explicit local Social Space open/invitation-only policy data (absent means open) and user invitations. Direct/inherited owners equally issue and revoke; users self-accept; repeat calls are idempotent and revocation removes pending or accepted access. Owners have no access bypass, and eligibility is not participation. See [human approval](docs/restricted-access-review.md) and [conformance evidence/limits](specification/README.md#restricted-access-conformance). No policy configuration operations, approval requests, expiry, ancestor policy composition or authentication. RN-027 remains Proposed and remaining OQ-006 questions stay open.

## Editor traceability (optional proof of concept)

[Traceability LSP](tooling/traceability-lsp/README.md) provides source-based definition, references and hover for Markdown UIDs and TypeScript/Gherkin/YAML relation annotations. It uses an isolated Python environment and project-local VS Code generic-client settings; see its installation instructions, client review, protocol tests and explicitly unverified editor integration. It does not replace or change the StrictDoc workflow below.

## Install, validate and generate specification documentation

### Installation (one-time)

Tested on Linux x86_64 with Python 3.14.4 and Node.js 24.16.0 (native TypeScript execution). Run from the repository root; requires `python3`, `node`, `npm`, `curl` and access to PyPI/npm. The manifest pins all direct and transitive specification dependencies. Bootstrap pip explicitly because the tested Python installation lacks `ensurepip`:

```sh
python3 -m venv --without-pip .venv
curl -fsSL https://bootstrap.pypa.io/get-pip.py -o /tmp/micro-social-get-pip.py
.venv/bin/python /tmp/micro-social-get-pip.py pip==25.3
.venv/bin/python -m pip install -r specification/requirements.txt
.venv/bin/python -m pip check
```

No `npm install` is needed. Type checking reuses `npx --yes --package typescript@5.9.3`; npm obtains that pinned compiler on demand or reuses its cache.

### Daily verification

```sh
npm run verify
```

Runs these commands in order, stopping immediately if any fails:

| Command | Validation |
|---|---|
| `npm test` | All `domain/*.test.ts` tests using `node:test` |
| `npm run test:spec` | Existing Gherkin/CEL validator using `.venv/bin/python` |
| `npm run typecheck` | Existing TypeScript 5.9.3 compiler command and `domain/tsconfig.json` |

Expected: 71 passing Node tests, 36 passing specification tests, and successful TypeScript compilation. Gherkin scenarios have manually derived executable domain tests; Gherkin itself is parsed, without application step bindings. See the [restricted-access verification evidence](specification/README.md#restricted-access-conformance) for the latest coverage and limitations.

### Generate specification documentation (independent)

StrictDoc export is not part of `npm run verify`. Run it separately when needed:

```sh
.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization
```

Open `build/specification/html/index.html`. Navigate to **Functional requirements → RF-001 / RF-002 / RF-003 / RF-004 / RF-010 / RF-011 / RF-012 / RF-014 / RF-015 / RF-018**, **Business rules → RN-003 / RN-004 / RN-005 / RN-006 / RN-007 / RN-009 / RN-012 / RN-013 / RN-014 / RN-015 / RN-016 / RN-022 / RN-024 / RN-026**, or the **Decision** sections of **DD-001 / DD-002 / DD-003 / DD-004 / DD-006 / DD-007**. Their native **RELATIONS (File)** links open the annotated Gherkin and CEL ranges; requirement links on those source pages return directly to the original document's UID.

The root `strictdoc_config.py` exports only the authoritative functional requirements, business rules and decisions DD-001/DD-002/DD-003/DD-004/DD-006/DD-007, plus twenty DSL source files. Repository READMEs and their manual navigation are not exported. Experiments, generated output and virtual environments are excluded; generated output and `.venv` are also ignored by Git.
