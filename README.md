# micro-social

An event-centric social platform for ephemeral communities, developed through top-down functional definition, traceable structured specification, domain modeling and verification (including formal methods where justified).

## Functional analysis baseline — v1.0 (2026-12-30)

Micro-social organizes temporary social interaction around events, while persistent thematic communities support event discovery and subscriptions. The first intended proof of concept is an indie music community; the same domain should support other contexts, such as live discussion of a film.

This repository currently contains domain analysis, not application code. The baseline records accepted human decisions separately from proposals and unresolved questions.

## Reading order

1. [Product vision](discovery/vision.md), [scope](discovery/scope.md), and [principles](discovery/design-principles.md)
2. [Glossary](domain/glossary.md), [conceptual model](domain/conceptual-model.md), [relationships](domain/relationships.md), [lifecycles](domain/lifecycles.md), and [policies](domain/policies.md)
3. [Functional requirements](requirements/functional.md), [business rules](requirements/business-rules.md), and [candidate scenarios](requirements/scenarios.md)
4. [Domain decision records](decisions/README.md) and [open questions](discovery/open-questions.md)
5. [Structured specification and verification](specification/README.md)

## Engineering workflow

Micro-social is [Experiment 001](https://github.com/rfranr/beyond-codegen-framework/tree/main/experiments/001-social-microcommunities) of the Beyond Codegen Framework (v0.2 provisional).

Functional definition is the starting point. Domain modeling and structured specification (DSL or equivalent) evolve together, with explicit bidirectional traceability to functional requirements. Derive test specifications from the structured representation; formal specifications are optional where justified. Modeling and verification may reveal questions that require revisiting the functional definition.

These are iterative, mutually informing activities, not sequential project-wide phases. Work can proceed on sufficiently understood functional scope while other questions remain open. Implementation requires sufficiently modeled behavior and agreed acceptance criteria for the scope being implemented, not completion of every question across the project. Verify conformance continuously and return to the functional definition when adding, modifying or removing functionality. The exact readiness criteria remain experimental and require human agreement.

Only accepted decisions are normative. Proposed rules and examples require human approval before becoming normative. Do not select architecture, technology, storage models or a DSL merely to fill a gap. Preserve identifiers when revising requirements; record changed decisions explicitly.

No DSL, architecture, infrastructure or implementation has been selected.
