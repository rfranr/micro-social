# OpenFastTrace experiment (isolated; not an adoption decision)

## Authority and scope

Baseline: `main` at **94e0f998ca3de3f300a056b5636c6b7f05609b5f**.
Framework baseline: **e1c1fe051cc079e6ba12de08b0be21feedff60fe** (v0.2 provisional).
Branch: `experiment/openfasttrace`. No approved functional or domain file is changed.

This directory alone contains experimental candidates, fixtures and evidence for
RF-014, RN-009, RN-010, RN-012 and accepted DD-003. The only copied natural-language
statements are the minimal isolated input fixture, not a second production source
or an intermediate mapping document. Links live in the artifacts themselves.
Source references: [functional](../../requirements/functional.md),
[business rules](../../requirements/business-rules.md),
[illustrative scenarios](../../requirements/scenarios.md),
[policies](../../domain/policies.md), [conceptual model](../../domain/conceptual-model.md),
[DD-003](../../decisions/003-capability-composition.md).

Markdown and Gherkin describe accepted restriction/suspension semantics. The pure
Quint fragment expresses intersection and a subset predicate, not a complete
hierarchical or temporal model. Preservation is represented by leaving local
configuration as an unchanged input, not a verified transition system. No first-time
selection of unavailable capabilities, in-flight work, capability dependencies,
access policy, architecture or application behavior is decided. OQ-005 remains open.
Gherkin scenarios are illustrative specification candidates, not newly approved
acceptance tests. Language candidates do not mandate framework technologies.

## Install (Linux x86_64; no root)

Prerequisites: Python 3.12+ (safe tar extraction), Node.js 24 and npm, Git, network
for the initial downloads. Runtime/checking versions observed are in
`evidence/commands.json`; all npm dependency versions/integrities are in
`package-lock.json`. Direct tools: OFT **4.10.0**, Zulu JRE **21.0.6+7**
(Zulu21.40+17), Quint **0.35.1**, Gherkin **43.1.2**, Cucumber messages **35.0.0**.
The JRE is a reproducibility pin, **not a recommendation to deploy an old runtime**.
OFT requires Java 17+; a maintained Java runtime can be supplied through `JAVA`.

From this directory:

```sh
python3 setup.py
npm ci --ignore-scripts
python3 run.py
```

`setup.py` downloads checksum-pinned JAR/JRE into ignored `.tools/` only; no global
install. The checksums were measured from the exact downloaded artifacts, not
claimed as independently authenticated signatures. npm lifecycle scripts are not
needed. The test driver invokes tools, copies fixtures and asserts expected
observations; it does not calculate trace links or supply missing OFT functionality.
`output/cases/` holds mutations, never the approved baseline or authored fixture.
A failed assertion is a failed reproduction, not an accepted skip.

## Commands without an editor

```sh
.tools/jre/bin/java -jar .tools/openfasttrace-4.10.0.jar help
# Supported subset: explicitly excludes mdl AND its coverage needs.
.tools/jre/bin/java -jar .tools/openfasttrace-4.10.0.jar trace \
  -c BLACK_AND_WHITE -v ALL -a req,rule,scn artifacts
# Full scope: expected exit 1, missing mdl, NOT a successful validation.
.tools/jre/bin/java -jar .tools/openfasttrace-4.10.0.jar trace \
  -c BLACK_AND_WHITE -v ALL artifacts
.tools/jre/bin/java -jar .tools/openfasttrace-4.10.0.jar convert -s artifacts
node_modules/.bin/quint typecheck artifacts/capabilities.qnt
node check-gherkin.cjs artifacts/capabilities.feature
```

`run.py` also creates `output/navigation.html`. Its internal hyperlinks navigate in
both directions, with source path/line labels; opening an external source editor is
not required or tested. The XML export supplies IDs, revisions, origins and links
for editor-independent inspection. It is an output, not a hand-maintained mapping.
Do not scan the repository root: experiment reports, evidence and mutation copies
are not authoritative input. There is deliberately no extra configuration file:
the input directory and native artifact-type filter are the complete CLI configuration.

## Conventions under test

- Stable existing IDs are names inside `type~name~revision`; artifact type and
  revision are explicit experimental metadata, distinct from Git history.
- `Needs` declares required coverage types; a missing type is only checked when
  it is included in the import profile. Broad filters can hide gaps.
- Markdown `Covers` and native Gherkin `@id:` / `# Covers:` provide direct links.
  No intermediate specification document or duplicate inverse links are needed.
- A `.qnt` comment carries a full named coverage tag, with multiple rule origins.
  It is intentionally left at its real extension; no renamed proxy or adapter.
- OFT exports default status `approved` even for these experimental items. That
  metadata is **not human approval**. The directory's non-normative status governs.
- Revision updates and review of related content remain human responsibilities.

See [RESULTS.md](RESULTS.md) for all test outcomes and guarantee boundaries, and
[evidence](evidence/) for the actual command arguments, exits and outputs.
