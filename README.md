# micro-social

An event-centric social platform for ephemeral communities, developed through top-down domain analysis, DSL-based specification, and formal verification.

## Functional analysis baseline — v1.0 (2026-12-30)

Micro-social organizes temporary social interaction around events, while persistent thematic communities support event discovery and subscriptions. The first intended proof of concept is an indie music community; the same domain should support other contexts, such as live discussion of a film.

This repository currently contains domain analysis, not application code. The baseline records accepted human decisions separately from proposals and unresolved questions.

## Reading order

1. [Product vision](discovery/vision.md), [scope](discovery/scope.md), and [principles](discovery/design-principles.md)
2. [Glossary](domain/glossary.md), [conceptual model](domain/conceptual-model.md), [relationships](domain/relationships.md), [lifecycles](domain/lifecycles.md), and [policies](domain/policies.md)
3. [Functional requirements](requirements/functional.md), [business rules](requirements/business-rules.md), and [candidate scenarios](requirements/scenarios.md)
4. [Domain decision records](decisions/README.md) and [open questions](discovery/open-questions.md)
5. [Future formal specification](specification/README.md)

## Engineering workflow

Human intent → organic analysis → structured functional analysis → formal specification → specification validation → technical design → implementation → conformance verification.

Only accepted decisions are normative. Proposed rules and examples require human approval before becoming normative. Do not select architecture, technology, storage models or a DSL merely to fill a gap. Preserve identifiers when revising requirements; record changed decisions explicitly.

No DSL, architecture, infrastructure or implementation has been selected.
