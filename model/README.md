# Micro-social — functional model

This is the product model (M1): the problem, domain vocabulary, intended behavior and its structured specification. Start here to understand or change what Micro-social must do. The [metamodel (M2)](../framework/metamodel/README.md) defines how these artifacts are modeled; it does not define the product.

## Product intent

[Product vision](discovery/vision.md) describes an event-centric social platform: persistent thematic communities help people discover events, while temporary social spaces provide the context for interaction.

Read the [scope](discovery/scope.md) and [design principles](discovery/design-principles.md) for boundaries and accepted intent.

## Navigate the domain

- [Platform](domain/glossary.md#platform)
  - [Community](domain/glossary.md#community)
    - [Event](domain/glossary.md#event)
      - [Social Space](domain/glossary.md#social-space)
- [Actors and roles](domain/glossary.md#actors-and-roles)
- [Other domain concepts](domain/glossary.md#other-domain-concepts)

This is the navigation hierarchy of the conceptual model, not an implementation hierarchy. Consult the [conceptual model](domain/conceptual-model.md), [relationships and cardinalities](domain/relationships.md), [lifecycles](domain/lifecycles.md), and [policies](domain/policies.md) for the actual definitions.

## Navigate by functionality

The links below are a reading index, not additional requirements.

| Functional area | Requirements |
| --- | --- |
| Thematic communities and subscriptions | [RF-001](requirements/functional.md#rf-001), [RF-002](requirements/functional.md#rf-002), [RF-003](requirements/functional.md#rf-003), [RF-009](requirements/functional.md#rf-009) |
| Events, scheduling, interest and notifications | [RF-004](requirements/functional.md#rf-004), [RF-005](requirements/functional.md#rf-005), [RF-010](requirements/functional.md#rf-010), [RF-017](requirements/functional.md#rf-017), [RF-019](requirements/functional.md#rf-019) |
| Social spaces and participation | [RF-006](requirements/functional.md#rf-006), [RF-011](requirements/functional.md#rf-011), [RF-012](requirements/functional.md#rf-012), [RF-013](requirements/functional.md#rf-013) |
| Contextual capabilities and authority | [RF-014](requirements/functional.md#rf-014), [RF-015](requirements/functional.md#rf-015), [RF-018](requirements/functional.md#rf-018) |
| Ephemerality and individual history | [RF-007](requirements/functional.md#rf-007), [RF-008](requirements/functional.md#rf-008), [RF-016](requirements/functional.md#rf-016) |

For constraints and examples, see the [business rules](requirements/business-rules.md) and [scenarios](requirements/scenarios.md). For detailed contracts and Gherkin/YAML/CEL, browse the [structured specification](specification/README.md).

## Change the model

Start with the affected requirement, business rule or domain concept. Consult its originating [domain decisions](decisions/README.md) and [open questions](discovery/open-questions.md) before refining behavior. Keep the existing UIDs and update links rather than duplicating definitions. Open questions outside the current scope may remain unresolved.

Run `npm run validate:metamodel` from the repository root to check model conformance. See [verification](../verification/README.md) and [native traceability navigation](../README.md#generate-specification-documentation) for how the model is connected to evidence and implementation.
