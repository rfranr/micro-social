# Functional metamodel (M2)

**Status:** provisional executable metamodel for the existing Micro-social method, not a new domain baseline or a released framework.

Start here when authoring or reviewing a functional model. This document explains what each artifact owns, how the artifacts connect, and which constraints are currently executable. The [native grammar](../../traceability.gra.md) is the authoritative executable definition of fields and outgoing relation roles. [constraints.yaml](constraints.yaml) supplies only the complementary destination-type restrictions; this guide explains them, not a parallel schema.

## 1. Scope and modeling levels

- **M2 – metamodel:** the vocabulary of artifact types, responsibilities, relation roles and model-conformance rules. Independent of a particular business domain in intent; currently being validated in Micro-social.
- **M1 – functional model:** product-specific instances of these artifact types, e.g. RF-002 is a FUNCTIONAL_REQUIREMENT and DC-COMMUNITY is a DOMAIN_ENTITY. Structured contracts and scenarios refine that model. They may evolve with the functional definition.
- **M0 – domain instances:** actual or representative users, events and communities. Code implements the specified behavior; it is not itself M0 merely because it implements M1. Tests exercise representative instances and provide evidence.

A conforming M1 can be incomplete. The [existing engineering workflow](../../README.md#engineering-workflow) permits iterative refinement and open questions outside the scope being implemented. Model conformance does not establish functional correctness, completeness or implementation readiness.

## 2. Artifact responsibilities and sources of truth

The following responsibilities consolidate existing usage; review them before making any more restrictive rules.

| Artifact type | Information it owns | Current authoritative location |
| --- | --- | --- |
| `VISION_PRINCIPLE` | High-level product intent and direction; not detailed behavior. | [Vision](../../discovery/vision.md) |
| `ACTOR` | Subject that interacts with the system; identity in the functional vocabulary, not a runtime class. | [Glossary](../../docs/domain/glossary.md) |
| `DOMAIN_ENTITY` | Definition of an identifiable domain object; not storage or a class design. | [Glossary](../../docs/domain/glossary.md) |
| `DOMAIN_CONCEPT` | Meaning of a domain term, including roles and derived or relational concepts not separately classified as actors/entities. | [Glossary](../../docs/domain/glossary.md) |
| `DOMAIN_RELATION` | Conceptual association, endpoints, mediating concept if any, multiplicity and approval status. | [Relationships](../../docs/domain/relationships.md) |
| `FUNCTIONAL_REQUIREMENT` | Required observable behavior and its approval status; optional fit criterion and rationale. | [Functional requirements](../../requirements/functional.md) |
| `BUSINESS_RULE` | Domain restriction or policy governing behavior; not a test or implementation strategy. | [Business rules](../../requirements/business-rules.md) |
| `DOMAIN_DECISION` | Human decision, its context and justification; distinguishes approved choices from proposals. | [Decision records](../../decisions/README.md) |
| `OPEN_QUESTION` | Unresolved details, alternatives and subsequent human clarification; does not itself impose unapproved behavior. | [Open questions](../../discovery/open-questions.md) |
| `CONTRACT` | Refined operation semantics grounded in requirements/decisions/rules; conditions and outcomes, not architecture. | [Structured contracts](../capabilities.md) (currently two typed nodes) |
| `SCENARIO` | Illustrative behavior or candidate example used to refine and verify the model; not automatically an executable or approved test. | [Scenarios](../../requirements/scenarios.md) |

Keep the definition in its owning artifact and link to it from dependent artifacts. Use narrative SECTION and TEXT elements for organization/explanation; these are grammar elements, not additional functional artifact types. The physical locations above describe Micro-social, not mandatory directory names for future consumers.

Other documents (scope, design principles, conceptual model, lifecycles, policies, DSL-specific specification records) also contain functional information, but are not all represented as typed nodes. Do not silently discard or promote such information. Resolve responsibility overlaps through human review (including decisions or clarifications that restate requirements).

### Authoring syntax

Use `**Grammar**: @traceability` and the explicit node type in a document included by [project configuration](../../strictdoc_config.py). For the eleven functional types the grammar requires UID, title and statement, with STATUS required on selected types; only FUNCTIONAL_REQUIREMENT declares optional FIT_CRITERION and RATIONALE. Consult the grammar rather than copying the field definitions here. Status values are currently strings, not a closed enumeration. No EARS sentence syntax is enforced and fit criteria are not mandatory across all requirements.

## 3. Typed relation inventory

Read each row as **source — role → target**. The outgoing source/role is declared in the native grammar. The following target types were observed in the baseline and are now enforced by [constraints.yaml](constraints.yaml) as a provisional role-based allow-list. The YAML is authoritative; this table explains the initial mapping. The reverse labels are the native view of the same edge, not separately authored facts. StrictDoc calls these edges Parent relations even when the semantic relationship is not a hierarchy.

| Source | Role (reverse) | Observed target type(s) |
| --- | --- | --- |
| FUNCTIONAL_REQUIREMENT | Decision basis (Basis for) | DOMAIN_DECISION |
| FUNCTIONAL_REQUIREMENT | Vision basis (Basis for) | VISION_PRINCIPLE |
| FUNCTIONAL_REQUIREMENT | Governing rule (Governs) | BUSINESS_RULE |
| FUNCTIONAL_REQUIREMENT | Open issue (Open issue for) | OPEN_QUESTION |
| FUNCTIONAL_REQUIREMENT | Concerns concept (Concerned by) | ACTOR, DOMAIN_ENTITY, DOMAIN_CONCEPT |
| BUSINESS_RULE | Decision basis (Basis for) | DOMAIN_DECISION |
| BUSINESS_RULE | Constrains requirement (Constrained by) | FUNCTIONAL_REQUIREMENT |
| SCENARIO | Illustrates (Illustrated by) | BUSINESS_RULE, FUNCTIONAL_REQUIREMENT, CONTRACT |
| SCENARIO | Uses observations from (Supplies observations for) | CONTRACT |
| SCENARIO | Open issue (Open issue for) | OPEN_QUESTION |
| CONTRACT | Contract basis (Specified by contract) | FUNCTIONAL_REQUIREMENT |
| CONTRACT | Decision basis (Basis for) | DOMAIN_DECISION |
| CONTRACT | Governing rule (Governs) | BUSINESS_RULE |
| DOMAIN_RELATION | Endpoint (Relationship) | ACTOR, DOMAIN_ENTITY, DOMAIN_CONCEPT |
| DOMAIN_RELATION | Mediated by (Mediates) | DOMAIN_CONCEPT |

For illustration, RF-002 has Decision basis links to DD-001 and DD-006, plus Concerns concept links to an actor, an entity and a domain concept. StrictDoc alone accepts a different target type for Decision basis; the complementary validator now rejects it.

Two distinct cardinality concepts must remain separate:

- **M2 relation cardinality:** number of links allowed or required per artifact (e.g. number of Endpoint edges on a DOMAIN_RELATION). No explicit minimum/maximum link count is declared in the current grammar. All nine current DOMAIN_RELATION records happen to have two endpoints, three have a mediator. This is observation, not an approved universal rule.
- **M1 domain cardinality:** business multiplicity stated by a particular DOMAIN_RELATION, including unresolved qualifications. It belongs to the domain model, not to M2.

Composite DOMAIN_ENTITY and SECTION nodes organize the generated table of contents by heading nesting. This is navigation, not a second domain graph, containment constraint or inheritance declaration.

### Evidence and traceability outside the typed document graph

The File relation is declared for FUNCTIONAL_REQUIREMENT, BUSINESS_RULE, DOMAIN_DECISION, OPEN_QUESTION, SCENARIO, VISION_PRINCIPLE and CONTRACT. Source markers and the [export configuration](../../strictdoc_config.py) associate DSL, TypeScript and test files with UIDs. They connect artifacts to evidence without adding a TEST type or claiming that any linked file proves a requirement. Gherkin, YAML/CEL and executable test artifacts retain their own syntax and semantics. Implementation evidence is kept in [verification records](../README.md), not as a new functional field; historical relocated notes remain [pending consolidation](../implementation-evidence.md).

## 4. Conformance today

| Check | Current enforcement | Evidence / limitation |
| --- | --- | --- |
| Declared types, required fields and allowed fields | Native grammar | Existing grammar probes reject missing UID/status, untyped requirement and undeclared Implementation field. |
| Outgoing relation role | Native grammar | Existing probe rejects Illustrates on a functional requirement. |
| Referenced UID exists | Native document graph | Missing target rejected by export probe. |
| UID uniqueness | Native document graph, regression | Duplicate UID within a document rejected by probe; existing export test also checks uniqueness across exported document UIDs. |
| Directed Parent graph cycles | Native document graph | Two-node cycle rejected by export probe. This is not a proof of absence of cyclic business behavior. |
| Document and file links, inverse navigation, source ranges | Existing regression | [Traceability tests](../test_strictdoc_traceability.py) compare expected document edges and check forward/backward links. Snapshot assertions protect this project, not general M2 cardinality or coverage. |
| Target artifact type compatibility | Complementary declarative validator | Native export accepts Decision basis pointing to DOMAIN_CONCEPT; `validate.py` rejects it under the current YAML. |
| Relation minimum/maximum | Not enforced | DOMAIN_RELATION with no endpoints accepted by export. |
| Status allowed values and transitions | Not enforced | Arbitrary status string accepted by export. |
| Semantic content, EARS, atomicity, unique ownership of information | Human review | Free-form implementation prose accepted in a functional statement. |
| Completeness, test coverage and test evidence sufficiency | Scoped human review and existing behavioral tests | A linked source or candidate scenario is not proof; no global coverage gate. |
| Unresolved questions | Allowed | A valid OPEN_QUESTION without resolution accepted by export. |

### Executable M2 and developer workflow

The Python validator uses StrictDoc 0.33.1's project loader, traceability index and document iterator. It builds a transient in-memory view of the selected document graph; there is no second authored model, regex parser, HTML scraping or new dependency. Native document validation runs while building the index; File relationships remain handled by the existing traceability tests.

- `npm run validate:metamodel`: validate the actual model against `constraints.yaml`.
- `npm run test:metamodel`: run isolated positive/negative fixtures with the same grammar.
- `npm run verify`: both of the above before the existing behavior, DSL, typecheck and traceability suite.

Every named Parent role declared in the project grammar must have exactly one nonempty list of allowed target types in YAML. Unknown or missing roles, duplicate keys, unknown types and malformed lists are configuration errors. Role definitions and source types remain in StrictDoc. All current roles have consistent destination meaning across their declared sources; no source-specific override is needed yet. The initial checker handles named Parent edges only; other document relation kinds require explicit design rather than being silently accepted. A valid but incomplete model need not have any particular relationship or resolve open questions.

The decisive regression uses the same syntactically valid wrong-target document and unchanged validator: the default constraints reject it, changing only the YAML accepts it, restoring the YAML rejects it again. The fixture tests also cover cross-document targets, incomplete link coverage and configuration mistakes. This is a local executable check, not a new remote branch-protection policy. Neither the complementary check nor native validation establishes completeness or semantic correctness.

## 5. Consolidation snapshot and next decisions

Inventory against main commit [a2e492c](https://github.com/rfranr/micro-social/commit/a2e492c9fa48751dc01aeddd2bab3dd0732d55c9) (after PR #26): 113 identified functional nodes in the selected documents, 11 functional types and 149 explicit outgoing document edges (excluding inverse views and file links). Counts by type: 19 requirements, 27 rules, 7 decisions, 17 questions, 12 scenarios, 1 vision principle, 2 contracts, 4 entities, 2 actors, 13 concepts and 9 domain relations. The extracted edge pairs match the 149 pairs in the existing regression inventory. These are historical observations, not constraints.

StrictDoc 0.33.1 was probed with isolated minimal documents using the unchanged grammar: valid example, missing target, duplicate UID, wrong target type, no endpoints, arbitrary status, two-node cycle, implementation prose and open question. The table records the observed results. Both existing traceability tests also passed locally against the matching grammar, document and test blobs.

Review before imposing any additional gate:

1. Review the responsibilities and provisional role-to-target policy before broadening it beyond Micro-social.
2. Agree which M2 cardinalities and status semantics are useful, and which gaps should remain permissible during exploration.
3. Add further missing deterministic checks only when justified, with positive and negative fixtures; reuse native validation. The first wrong-target-type regression is implemented. Do not make incomplete coverage a global merge blocker.
4. Keep functional truth and approval in M1, and implementation evidence outside its normative content. Resolve existing overlaps separately without rewriting approved semantics.

Do not introduce a new metamodel language or engine solely to express checks already handled by StrictDoc. When the method is stable, extract the generic responsibilities, grammar and conformance fixtures into the framework, retaining Micro-social as a consumer and example. This PR adds the provisional destination-type rule and its verification commands without changing functional artifacts or adding dependencies. Cardinalities, status semantics, EARS and Volere acceptance criteria remain outside this check.
