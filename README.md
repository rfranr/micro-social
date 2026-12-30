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

Detailed functional contracts, applicable decisions, scope boundaries and verification evidence are organized by DSL filename in the [specification index](specification/README.md). Authoritative requirements and business rules remain consolidated; approved decisions and unresolved questions remain in their existing records.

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

Expected: 71 passing Node tests, 36 passing specification tests, and successful TypeScript compilation. Gherkin scenarios have manually derived executable domain tests; Gherkin itself is parsed, without application step bindings. See the [restricted-access verification evidence](specification/restricted-access.md#restricted-access-conformance) for the latest coverage and limitations.

### Generate specification documentation (independent)

StrictDoc export is not part of `npm run verify`. Run it separately when needed:

```sh
.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization
```

Open `build/specification/html/index.html`. Navigate to **Functional requirements → RF-001 / RF-002 / RF-003 / RF-004 / RF-010 / RF-011 / RF-012 / RF-014 / RF-015 / RF-018**, **Business rules → RN-003 / RN-004 / RN-005 / RN-006 / RN-007 / RN-009 / RN-012 / RN-013 / RN-014 / RN-015 / RN-016 / RN-022 / RN-024 / RN-026**, or the **Decision** sections of **DD-001 / DD-002 / DD-003 / DD-004 / DD-006 / DD-007**. Their native **RELATIONS (File)** links open the annotated Gherkin and CEL ranges; requirement links on those source pages return directly to the original document's UID.

The root `strictdoc_config.py` exports only the authoritative functional requirements, business rules and decisions DD-001/DD-002/DD-003/DD-004/DD-006/DD-007, plus twenty DSL source files. Repository READMEs and their manual navigation are not exported. Experiments, generated output and virtual environments are excluded; generated output and `.venv` are also ignored by Git.
