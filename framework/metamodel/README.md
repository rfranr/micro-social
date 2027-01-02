# Functional metamodel (M2)

**Status:** provisional executable metamodel, not a released framework or a domain baseline.

Start here when authoring or reviewing a functional model. This document explains what each artifact owns, how the artifacts connect, and which constraints are currently executable. The [native grammar](traceability.gra.md) is the authoritative executable definition of fields and outgoing relation roles. [constraints.yaml](constraints.yaml) supplies only the complementary destination-type restrictions; this guide explains them, not a parallel schema.

## 1. Scope and modeling levels

- **M2 – metamodel:** the vocabulary of artifact types, responsibilities, relation roles and model-conformance rules. Independent of a particular business domain.
- **M1 – functional model:** product-specific instances of these artifact types, e.g. an identified behavior is a FUNCTIONAL_REQUIREMENT and an identifiable business object is a DOMAIN_ENTITY. Structured contracts and scenarios refine that model. They may evolve with the functional definition.
- **M0 – domain instances:** actual or representative instances of the specified domain objects. Code implements the specified behavior; it is not itself M0 merely because it implements M1. Tests exercise representative instances and provide evidence.

A conforming M1 can be incomplete. The framework allows iterative refinement and open questions outside the scope being implemented. Model conformance does not establish functional correctness, completeness or implementation readiness.

## 2. Artifact responsibilities

These responsibilities guide authoring and review; changes to them require methodological agreement.

| Artifact type | Information it owns |
| --- | --- |
| `VISION_PRINCIPLE` | High-level product intent and direction; not detailed behavior. |
| `ACTOR` | Subject that interacts with the system; identity in the functional vocabulary, not a runtime class. |
| `DOMAIN_ENTITY` | Definition of an identifiable domain object; not storage or a class design. |
| `DOMAIN_CONCEPT` | Meaning of a domain term, including roles and derived or relational concepts not separately classified as actors/entities. |
| `DOMAIN_RELATION` | Conceptual association, endpoints, mediating concept if any, multiplicity and approval status. |
| `FUNCTIONAL_REQUIREMENT` | Required observable behavior and its approval status; optional fit criterion and rationale. |
| `BUSINESS_RULE` | Domain restriction or policy governing behavior; not a test or implementation strategy. |
| `DOMAIN_DECISION` | Human decision, its context and justification; distinguishes approved choices from proposals. |
| `OPEN_QUESTION` | Unresolved details, alternatives and subsequent human clarification; does not itself impose unapproved behavior. |
| `CONTRACT` | Refined operation semantics grounded in requirements/decisions/rules; conditions and outcomes, not architecture. |
| `SCENARIO` | Illustrative behavior or candidate example used to refine and verify the model; not automatically an executable or approved test. |

Keep the definition in its owning artifact and link to it from dependent artifacts. Use narrative SECTION and TEXT elements for organization/explanation; these are grammar elements, not additional functional artifact types. Consumers choose their own physical file locations.

A consumer may also have functional information in narrative records outside typed nodes. Do not silently discard or promote such information. Resolve responsibility overlaps through human review (including decisions or clarifications that restate requirements).

### Authoring syntax

Use `**Grammar**: @traceability` and the explicit node type in a document included by the consumer's StrictDoc project configuration. For the eleven functional types the grammar requires UID, title and statement, with STATUS required on selected types; only FUNCTIONAL_REQUIREMENT declares optional FIT_CRITERION and RATIONALE. Consult the grammar rather than copying the field definitions here. Status values are currently strings, not a closed enumeration. No EARS sentence syntax is enforced and fit criteria are not mandatory across all requirements.

## 3. Typed relations

Read each row as **source — role → target**. The outgoing source/role is declared in the native grammar. The following target types are enforced by [constraints.yaml](constraints.yaml) as a provisional role-based allow-list. The YAML is authoritative; this table explains the initial mapping. The reverse labels are the native view of the same edge, not separately authored facts. StrictDoc calls these edges Parent relations even when the semantic relationship is not a hierarchy.

| Source | Role (reverse) | Allowed target type(s) |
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

A Decision basis link to a DOMAIN_CONCEPT is syntactically valid in StrictDoc but rejected by the complementary validator.

Two distinct cardinality concepts must remain separate:

- **M2 relation cardinality:** number of links allowed or required per artifact (e.g. number of Endpoint edges on a DOMAIN_RELATION). No explicit minimum/maximum link count is declared in the current grammar. Neither a minimum endpoint count nor a maximum mediator count has been agreed.
- **M1 domain cardinality:** business multiplicity stated by a particular DOMAIN_RELATION, including unresolved qualifications. It belongs to the domain model, not to M2.

Composite DOMAIN_ENTITY and SECTION nodes organize the generated table of contents by heading nesting. This is navigation, not a second domain graph, containment constraint or inheritance declaration.

### Evidence and traceability outside the typed document graph

The File relation is declared for FUNCTIONAL_REQUIREMENT, BUSINESS_RULE, DOMAIN_DECISION, OPEN_QUESTION, SCENARIO, VISION_PRINCIPLE and CONTRACT. Source markers and consumer export configuration associate specification, source and test files with UIDs. They connect artifacts to evidence without adding a TEST type or claiming that any linked file proves a requirement. Gherkin, YAML/CEL and executable test artifacts retain their own syntax and semantics. Consumers keep implementation evidence in verification records, not as a new normative functional field.

## 4. Conformance

| Check | Current enforcement | Evidence / limitation |
| --- | --- | --- |
| Declared types, required fields and allowed fields | Native grammar | Existing grammar probes reject missing UID/status, untyped requirement and undeclared Implementation field. |
| Outgoing relation role | Native grammar | Existing probe rejects Illustrates on a functional requirement. |
| Referenced UID exists | Native document graph | Missing target rejected by export probe. |
| UID uniqueness | Native document graph, regression | Duplicate UID within a document rejected by probe; consumer regressions may also check uniqueness across exported document UIDs. |
| Directed Parent graph cycles | Native document graph | Two-node cycle rejected by export probe. This is not a proof of absence of cyclic business behavior. |
| Document and file links, inverse navigation, source ranges | Native graph and consumer regressions | Consumers may assert their expected document edges and evidence links. Snapshot assertions are not general M2 cardinality or coverage rules. |
| Target artifact type compatibility | Complementary declarative validator | Native export accepts Decision basis pointing to DOMAIN_CONCEPT; `validate.py` rejects it under the current YAML. |
| Relation minimum/maximum | Not enforced | DOMAIN_RELATION with no endpoints accepted by export. |
| Status allowed values and transitions | Not enforced | Arbitrary status string accepted by export. |
| Semantic content, EARS, atomicity, unique ownership of information | Human review | Free-form implementation prose accepted in a functional statement. |
| Completeness, test coverage and test evidence sufficiency | Scoped human review and existing behavioral tests | A linked source or candidate scenario is not proof; no global coverage gate. |
| Unresolved questions | Allowed | A valid OPEN_QUESTION without resolution accepted by export. |

### Executable M2 and developer workflow

The [StrictDoc adapter](../adapters/strictdoc.py) uses StrictDoc 0.33.1's project loader, traceability index and document iterator. It supplies plain graph values to the [conformance core](../validation.py), which imports no StrictDoc code and knows neither consumer layouts nor artifact names. It builds a transient in-memory view of the selected document graph; there is no second authored model, regex parser, HTML scraping or new dependency. Native document validation runs while building the index; File relationships remain handled by native traceability and consumer-specific tests.

- `python -m framework.validate --project /path/to/consumer`: validate a consumer's actual model against the framework's bundled constraints (or a supplied `--constraints` file).
- `python -m unittest discover -s framework/tests`: run the isolated framework fixtures from the directory containing the framework package.
- Consumers integrate these commands into their own verification pipeline.

Every named Parent role declared in the project grammar must have exactly one nonempty list of allowed target types in YAML. Unknown or missing roles, duplicate keys, unknown types and malformed lists are configuration errors. Role definitions and source types remain in StrictDoc. All current roles have consistent destination meaning across their declared sources; no source-specific override is needed yet. The initial checker handles named Parent edges only; other document relation kinds require explicit design rather than being silently accepted. A valid but incomplete model need not have any particular relationship or resolve open questions.

The decisive regression uses the same syntactically valid wrong-target document and unchanged validator: the default constraints reject it, changing only the YAML accepts it, restoring the YAML rejects it again. The fixture tests also cover cross-document targets, incomplete link coverage and configuration mistakes. A core-only test uses arbitrary types and a graph constructed without StrictDoc, and checks that StrictDoc is not imported. This is a local executable check, not a new remote branch-protection policy. Neither the complementary check nor native validation establishes completeness or semantic correctness. The framework requires StrictDoc and PyYAML; consumers currently provision them with their own pinned environment.

## 5. Evolution

Review the provisional roles and target policy before broadening it to new domains. Add only missing deterministic checks with positive and negative fixtures; reuse native validation. Cardinalities, status lifecycle, EARS and Volere acceptance criteria remain outside the current checks. Do not make incomplete coverage a global merge blocker or create a new metamodel language solely to express checks already handled by StrictDoc.

The framework must not import or link to a consumer's functional artifacts. Consumer binding, domain observations, implementation evidence and project-specific regressions remain outside this directory.
