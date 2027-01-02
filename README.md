# micro-social

An event-centric social platform for ephemeral communities, developed through top-down functional definition, traceable structured specification, domain modeling and verification (including formal methods where justified).

## Functional analysis baseline — v1.0 (2026-12-30)

Micro-social organizes temporary social interaction around events, while persistent thematic communities support event discovery and subscriptions. The first intended proof of concept is an indie music community; the same domain should support other contexts, such as live discussion of a film.

This repository contains domain analysis and bounded in-memory TypeScript implementations for capability composition, persistent thematic communities, community subscriptions, event interest/following, event incorporation, future scheduling, social-space creation, hierarchical ownership and local invitation-only access, not a complete application. The baseline records accepted human decisions separately from proposals and unresolved questions.

## Repository layout

| Directory | Responsibility |
| --- | --- |
| [framework/](framework/metamodel/README.md) | Reusable M2 grammar, rules, adapter and framework tests |
| [model/](model/specification/README.md) | Product intent, domain model, decisions, functional requirements and DSL |
| `implementation/` | Software implementation and colocated domain tests |
| [verification/](verification/README.md) | Conformance and validation suites, review records and implementation evidence |
| [tooling/](tooling/traceability-lsp/README.md) | Editor navigation tooling |

These are responsibilities, not sequential phases. The project configuration and dependency manifests remain at the repository root.

## Reading order

1. [Product vision](model/discovery/vision.md), [scope](model/discovery/scope.md), and [principles](model/discovery/design-principles.md)
2. [Glossary](model/domain/glossary.md), [conceptual model](model/domain/conceptual-model.md), [relationships](model/domain/relationships.md), [lifecycles](model/domain/lifecycles.md), and [policies](model/domain/policies.md)
3. [Functional requirements](model/requirements/functional.md), [business rules](model/requirements/business-rules.md), and [candidate scenarios](model/requirements/scenarios.md)
4. [Domain decision records](model/decisions/README.md) and [open questions](model/discovery/open-questions.md)
5. [Structured specification](model/specification/README.md) and [verification](verification/README.md)

## Engineering workflow

Micro-social is [Experiment 001](https://github.com/rfranr/beyond-codegen-framework/tree/main/experiments/001-social-microcommunities) of the Beyond Codegen Framework (v0.3 provisional; RF-018 iteration: `e10478a825399b9065e678391fb61d2d95aab101`, following `templates/functional-iteration.md`).

Functional definition is the starting point. Domain modeling and structured specification (DSL or equivalent) evolve together, with explicit bidirectional traceability to functional requirements. Derive test specifications from the structured representation; formal specifications are optional where justified. Modeling and verification may reveal questions that require revisiting the functional definition.

These are iterative, mutually informing activities, not sequential project-wide phases. Work can proceed on sufficiently understood functional scope while other questions remain open. Implementation requires sufficiently modeled behavior and agreed acceptance criteria for the scope being implemented, not completion of every question across the project. Verify conformance continuously and return to the functional definition when adding, modifying or removing functionality. The exact readiness criteria remain experimental and require human agreement.

The [functional metamodel (M2)](framework/metamodel/README.md) is the authoring and review guide for artifact responsibilities, observed relation signatures, native validation and remaining conformance gaps. The [typed Markdown grammar](framework/metamodel/traceability.gra.md) remains the executable source for fields and outgoing relation roles; [complementary target-type constraints](framework/metamodel/constraints.yaml) enforce compatible document relation targets without adding product behavior. The [consumer adoption record](verification/reviews/framework-adoption.md) maps generic types to Micro-social documents and records the project inventory. Explicit implementation annotations remain in the [verification record](verification/implementation-evidence.md), pending consolidation.

Only accepted decisions are normative. Proposed rules and examples require human approval before becoming normative. Do not select architecture, technology, storage models or a DSL merely to fill a gap. Preserve identifiers when revising requirements; record changed decisions explicitly.

The [specification workspace](model/specification/README.md) uses Gherkin and YAML + CEL for bounded capability-composition, persistent-community, subscription, event-incorporation, scheduling, social-space, access and participation slices, with StrictDoc traceability. This is specification tooling, not a selection of application architecture or runtime.

Detailed functional contracts, applicable decisions and scope boundaries are organized by DSL filename in the [specification index](model/specification/README.md). Standalone verification evidence is in [verification/](verification/README.md); legacy mixed records retain their contents and anchors pending semantic consolidation. Authoritative requirements and business rules remain consolidated; approved decisions and unresolved questions remain in their existing records.

## Editor traceability (optional proof of concept)

[Traceability LSP](tooling/traceability-lsp/README.md) provides source-based definition, references and hover for Markdown UIDs and TypeScript/Gherkin/YAML relation annotations. It uses an isolated Python environment and project-local VS Code generic-client settings; see its installation instructions, client review, protocol tests and explicitly unverified editor integration. It does not replace or change the StrictDoc workflow below.

## Install, validate and generate specification documentation

### Installation (one-time)

Tested on Linux x86_64 with Python 3.14.4 and Node.js 24.16.0 (native TypeScript execution). Run from the repository root; requires `python3`, `node`, `npm`, `curl` and access to PyPI/npm. The manifest pins all direct and transitive specification dependencies. Bootstrap pip explicitly because the tested Python installation lacks `ensurepip`:

```sh
python3 -m venv --without-pip .venv
curl -fsSL https://bootstrap.pypa.io/get-pip.py -o /tmp/micro-social-get-pip.py
.venv/bin/python /tmp/micro-social-get-pip.py pip==25.3
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
```

Install the lockfile-pinned Node dependencies with `npm ci`; the native CEL tests use them. Type checking uses `npx --yes --package typescript@5.9.3`, which obtains that pinned compiler on demand or reuses its cache.

### Daily verification

```sh
npm run verify
```

Runs these commands in order, stopping immediately if any fails:

| Command | Validation |
|---|---|
| `npm run validate:metamodel` | Check the actual StrictDoc model against declarative target-type restrictions |
| `npm run test:metamodel` | Positive/negative model and M2 configuration fixtures, including changing only the declared rule |
| `npm test` | All `implementation/domain/*.test.ts` tests using `node:test` |
| `npm run test:spec` | Native TypeScript conformance tests and the Python Gherkin/CEL validator |
| `npm run typecheck` | TypeScript 5.9.3 compiler with `implementation/domain/tsconfig.json` |
| `npm run test:traceability` | Fresh temporary StrictDoc export; checks both directions of the document trace graph and verifies native source links, backlinks and line anchors |

Expected: metamodel conformance PASS, nine framework tests, 76 domain tests, 10 native specification tests, 38 Python specification tests, successful TypeScript compilation and one Micro-social StrictDoc HTML traceability test (typed-grammar acceptance/rejection now lives in the framework suite). Gherkin is syntax-checked, without application step bindings. When changing traceability, also run the [LSP protocol suite](tooling/traceability-lsp/README.md#verification).

### Generate specification documentation

The regression test discards its temporary export. To keep HTML for browsing, run:

```sh
.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization
```

Open `build/specification/html/index.html` and select **Business rules → RN-010**. Under **RELATIONS (File)**, open `capabilities.feature`, `capabilities.yaml`, `capabilities.ts` and `capabilities.test.ts`. On each source page, use **Go to requirement in document** for RN-010 to return to the rule, or use the RF-014 entry to reach the functional requirement. For native conformance, try **Functional requirements → RF-016**, which also links to the shared TypeScript cases and their native test runner.

### Navigate the domain model

In the generated HTML, open **Ubiquitous language**. Its native table of contents nests **Platform → Community → Event → Social Space**. **Actors and roles** and **Other domain concepts** are separate sections. Select an entity and follow its native child relations to related requirements (Concerned by) or relationship records (Relationship). For example, open **Community** and follow **RF-002**; the requirement links back through **Concerns concept**. The relationship records in **Relationships and cardinalities** own the existing multiplicity and approval status, and link to their endpoints and, where applicable, the mediating concept.

The tree is a *navigation grouping*, not a declaration of storage or inheritance or a new cardinality constraint. Cross-cutting relationships remain graph edges. The initial requirement-to-concept links cover a bounded selection, not exhaustive semantic coverage. The emitted TOC is based on the composite nodes and nested headings; StrictDoc does not generate an arbitrary semantic hierarchy from the relationship graph in this setup. No custom viewer or second model is generated.

To follow a document trace, open **Functional requirements → RF-014** and select **DD-003 (Decision basis)** under **RELATIONS (Parent)**. On DD-003, select **RF-014 (Basis for)** under **RELATIONS (Child)** to return. These are native StrictDoc relations; the role labels in [`traceability.gra.md`](framework/metamodel/traceability.gra.md) distinguish decision and vision bases, governing rules, open issues, and illustrative scenarios. An open-issue link does not imply approval or resolution.

`strictdoc_config.py` selects the exported documents and source files. For source traceability, recognized `@relation` markers continue to link Gherkin, YAML/CEL, TypeScript and executable tests to their specification UIDs. Ordinary Markdown links are separate: StrictDoc does not rewrite relative repository paths to generated HTML pages. Follow those citations from the repository Markdown. Repository READMEs are not exported. Generated HTML is ignored by Git.
