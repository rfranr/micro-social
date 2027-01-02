# Micro-social — framework adoption

Micro-social consumes the provisional [functional metamodel](../../framework/metamodel/README.md). Its [StrictDoc configuration](../../strictdoc_config.py) selects the M1 documents and source files and points to the framework's native grammar. The project scripts in [package.json](../../package.json) invoke framework conformance and fixtures before domain and specification verification. This document records **consumer-specific** information; it is not an additional normative functional artifact or part of the generic M2.

## Current artifact locations

| Artifact type | Current authoritative location |
| --- | --- |
| `VISION_PRINCIPLE` | [Vision](../../model/discovery/vision.md) |
| `ACTOR` | [Glossary](../../model/domain/glossary.md) |
| `DOMAIN_ENTITY` | [Glossary](../../model/domain/glossary.md) |
| `DOMAIN_CONCEPT` | [Glossary](../../model/domain/glossary.md) |
| `DOMAIN_RELATION` | [Relationships](../../model/domain/relationships.md) |
| `FUNCTIONAL_REQUIREMENT` | [Functional requirements](../../model/requirements/functional.md) |
| `BUSINESS_RULE` | [Business rules](../../model/requirements/business-rules.md) |
| `DOMAIN_DECISION` | [Decision records](../../model/decisions/README.md) |
| `OPEN_QUESTION` | [Open questions](../../model/discovery/open-questions.md) |
| `CONTRACT` | [Structured contracts](../../model/specification/capabilities.md) (currently two typed nodes) |
| `SCENARIO` | [Scenarios](../../model/requirements/scenarios.md) |

Other documents (scope, design principles, conceptual model, lifecycles, policies, DSL-specific specification records) also contain functional information, but are not all represented as typed nodes. Do not silently discard or promote such information. Resolve responsibility overlaps through human review (including decisions or clarifications that restate requirements).

## Historical baseline and evidence

Inventory against main commit [a2e492c](https://github.com/rfranr/micro-social/commit/a2e492c9fa48751dc01aeddd2bab3dd0732d55c9) (after PR #26): 113 identified functional nodes in the selected documents, 11 functional types and 149 explicit outgoing document edges (excluding inverse views and file links). Counts by type: 19 requirements, 27 rules, 7 decisions, 17 questions, 12 scenarios, 1 vision principle, 2 contracts, 4 entities, 2 actors, 13 concepts and 9 domain relations. The extracted edge pairs match the 149 pairs in the existing regression inventory. These are historical observations, not constraints.

StrictDoc 0.33.1 was probed with isolated minimal documents using the unchanged grammar: valid example, missing target, duplicate UID, wrong target type, no endpoints, arbitrary status, two-node cycle, implementation prose and open question. The [framework conformance matrix](../../framework/metamodel/README.md#4-conformance) records the capabilities established by those probes. Both existing traceability tests also passed locally against the matching grammar, document and test blobs.

RF-002 has Decision basis links to DD-001 and DD-006 and Concerns concept links to an actor, an entity and a domain concept. All nine DOMAIN_RELATION records in that baseline have two endpoints and three have a mediator. These observations are not a universal cardinality rule.

The existing [native traceability regression](../test_strictdoc_traceability.py) protects the consumer's document graph, the navigation hierarchy and file links. The framework's native grammar and target-type fixtures are now separate. Implementation evidence remains in the [verification records](../README.md), including [historical relocated notes pending consolidation](../implementation-evidence.md). M1 and the DSL remain unchanged.
