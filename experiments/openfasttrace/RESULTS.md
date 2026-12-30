# Observed results — OFT 4.10.0

## Evidence and interpretation

Executed on Linux x86_64 with Python 3.14.4, Node 24.16.0, npm 11.13.0,
Git 2.53.0, Zulu Java 21.0.6+7. Versions, all 33 evaluated CLI invocations,
exact arguments, exit codes, stdout and stderr are in
[evidence/commands.json](evidence/commands.json). Installation, audit and runner
invocations are in [evidence/setup-commands.json](evidence/setup-commands.json).
Native text reports, HTML and origin XML are retained alongside those receipts.
`run.py` assertions all completed; this means the observations reproduced,
**not that every evaluated capability passed**.

Two intentionally different profiles use the same original experimental artifacts:

| Profile | Native configuration | Actual result |
|---|---|---|
| Supported subset | `-a req,rule,scn` | Exit 0; `ok - 7 total` |
| Full scope | No artifact filter | Exit 1; `7 total, 3 direct, 1 transitive defects` |

The filter removes both model items and `mdl` coverage needs. Thus the subset is
**not evidence of full-scope completeness**. The full profile exposes missing
`mdl` on all three rules and a transitive defect on RF-014. No Quint item is
imported. Direct conversion of `artifacts/capabilities.qnt` exits 0 and returns
`<specdocument></specdocument>` with no warning. Successful import exit alone
would be an unsafe readiness check.

## Test matrix

Statuses assess the requested capability, not whether the negative test harness
worked. **PASS** = demonstrated for imported artifacts; **PARTIAL** = useful but
incomplete; **FAIL** = requested detection absent in supported artifacts;
**UNSUPPORTED** = representation not imported. `—` means not exercised by that
mutation; `N/A` means not applicable. Content detection means *automatic diagnosis
of change*, not merely displaying the current description. Semantic checking was
**absent in every test**. Revisions never detect changes unless a person changes
metadata; existing edges identify candidates for review, not semantic consequences.

| Test | Outcome | Automatic content detection | Manual revision management | Broken-reference detection | Missing traceability | Direct / indirect impact | Semantic consistency | Unsupported behavior |
|---|---|---|---|---|---|---|---|---|
| TC-01 requirement → spec/model | PARTIAL | N/A | ID/rev is link key | — | Full profile flags absent mdl | Native forward coverage list; transitive RF→rule→scenario traversable | No | Quint navigation |
| TC-02 spec/model → requirement | PARTIAL | N/A | ID/rev is link key | — | Same mdl gap | Native reverse `covers` and HTML links | No | Quint reverse links |
| TC-03 edit requirement, same ID/rev | FAIL | No alarm on contradictory RF-014 text | No increment; exit 0 | No broken key | No new gap | Existing graph only; no changed-item or impact set | No | Content/history comparison |
| TC-04 edit requirement, increment rev | PARTIAL | No; content not compared | RF-014 1→2; exit 1 | Three orphaned old links plus outdated links to rev 2 | RF-014 missing valid rule coverage | Four direct defective items; scenarios still `ok`, zero transitive defects | No | Automatic revisioning and full downstream impact set |
| TC-05 edit model, same ID/rev | UNSUPPORTED | No; subset/full reports byte-identical to their baselines | No increment | Model links not imported | Existing mdl gaps only | No model impact identified | No | `.qnt` content and links |
| TC-06 edit model, increment rev | UNSUPPORTED | No | Named tag 1→2 ignored; full report unchanged | No model revision edge to check | Existing mdl gaps only | No model impact identified | No | `.qnt` revisions; Gherkin control below does work |
| TC-07 independent edits in both representations | FAIL | No new alarm for changed RF, Quint, and opposite Gherkin outcome | All IDs/revs unchanged | Keys remain valid | Full profile only has baseline mdl gaps | No conflict/changed-set detection; ordinary links remain | No | Quint import; cross-representation semantic comparison |
| TC-08 remove referenced RF-014 | PASS | N/A; deletion detected via key absence | Unchanged references | Three `orphaned` rule links; exit 1 | Missing target exposed | Three direct defects; scenarios still `ok`, no transitive defects | No | No automatic complete downstream review set |
| TC-09 add spec with no functional origin | FAIL | No policy alarm | New `scn~no-origin~1` imported | No reference exists to break | No origin enforcement: exit 0, 8 items | No functional impact origin identified | No | Mandatory upward-origin policy; unannotated scenario also ignored |
| TC-10 move/rename, retain identities | PARTIAL | N/A | Identities preserved | No break for imported artifacts | Full model gaps unchanged | Subset report identical; exported source locations update | No | Quint identity/move tracking unobservable |
| TC-11 many-to-many | PARTIAL | N/A | Explicit revision-qualified links | Valid supported links | No subset gaps; full mdl gaps | RN-009←intersection/suspend; intersection→RN-009/RN-010 | No | Intended Quint edges remain absent |
| TC-12 transitive impacts | PARTIAL | No content/history analysis | RN-009 1→2 | Two scenarios have orphaned/outdated links | RN-009 loses valid scn coverage | 3 direct defects + RF-014 transitive defect; not a universal change-impact closure | No | Automatic arbitrary downstream impact discovery |

### Exact mutations and observations

- **TC-01/02:** Plain report has `covered shallow ← scn~intersection~1` on
  RN-009 and `covers → rule~RN-009~1` on the scenario. HTML contains reciprocal
  `href="#…"` links within the correct item sections, asserted by the runner.
  Origins identify `functional.md:18` and `capabilities.feature:5`. RF-014 reaches
  scenarios through the existing rules, not an intermediate specification copy.
  This is internal HTML/CLI navigation, not a tested IDE jump-to-source feature.
- **TC-03:** Replace RF-014 description with “Compose capabilities without
  hierarchical suspension. (INTENTIONAL MUTANT)”. OFT displays the new description
  but still says `ok - 7 total`. No Git comparison or fingerprint is performed.
- **TC-04:** Same content mutation plus only the RF-014 definition revision 1→2.
  Do not update incoming links. Result: `7 total, 4 direct, 0 transitive defects`.
  The imported scenarios remain `ok`: OFT's defect propagation is not a full
  descendant-impact walk from the changed requirement.
- **TC-05:** Change Quint intersection to union, keep the full named tag unchanged.
  Quint typecheck still exits 0 (both are well-typed); OFT's full and subset
  reports are byte-identical to their respective baselines.
- **TC-06:** Also increment that Quint tag's own revision to 2. Same full report.
  A separate native Gherkin control increments scenario `intersection` to rev 2:
  the new revision imports and the subset still passes. No item references that
  leaf revision, so its increment alone is not expected to break an edge. This
  does not establish Quint support or automatic detection of leaf-model changes.
- **TC-07:** Independently change RF-014 as in TC-03, Quint as in TC-05, and the
  first scenario outcome from “not effective” to “effective”. Subset still
  `ok - 7 total`; full scope still has only its baseline 3 direct/1 transitive
  model-coverage defects. It is not a semantic disagreement detector.
- **TC-08:** Remove only the RF-014 definition block. Result: `6 total, 3 direct,
  0 transitive defects`; rules identify `req~RF-014~1` as orphaned. Scenarios
  remain locally `ok`, reinforcing the impact-closure limitation.
- **TC-09:** Add a native identified scenario without `Covers`: exit 0, 8 items.
  Add another scenario without `@id`: still 8 items. Imported unlinked items and
  unimported source elements are different gaps; neither enforces functional
  origin automatically.
- **TC-10:** Move all three files into `moved/`, change basenames, retain extensions
  and IDs. Both text reports match baseline exactly; XML source paths update for
  Markdown/Gherkin. Quint remains absent, so no successful Quint relocation
  guarantee is inferred.
- **TC-11:** The baseline has two rules covered by `intersection`, while RN-009
  has both `intersection` and `suspend`. No pairwise mapping document is needed.
- **TC-12:** Increment only RN-009's definition revision. Result: `7 total,
  3 direct, 1 transitive defects`. Both scenarios identify outdated RN-009
  coverage, RN-009 has a direct coverage defect, and RF-014 is `not ok (transitive)`.
  This demonstrates recursive *coverage health*, not a time-aware semantic impact
  query, arbitrary dependency analysis, or complete bidirectional impact closure.

## Quint, native configuration and import investigation

The full named coverage tag is inside a valid Quint comment and directly names
all three functional rules. The pure fragment typechecks. The exact OFT 4.10.0
[input format reference](https://github.com/itsallcode/openfasttrace/blob/4.10.0/doc/user_guide/reference/input_format_support.md)
and [TagImporterFactory](https://github.com/itsallcode/openfasttrace/blob/4.10.0/importer/tag/src/main/java/org/itsallcode/openfasttrace/importer/tag/TagImporterFactory.java)
show that `.qnt` is not a default extension. This agrees with the empty native
conversion actually executed.

The Java API has `ImportSettings.pathConfigs` and configurable `PathConfig`
matchers. This is a plausible existing importer mechanism, **not executed here**.
The inspected [CLI import path](https://github.com/itsallcode/openfasttrace/blob/4.10.0/core/src/main/java/org/itsallcode/openfasttrace/core/cli/commands/AbstractCommand.java)
builds inputs/filter settings only; `help` exposes no extension/path-config option.
No supported stock-CLI configuration to import `.qnt` was found in this version.
This is a stock-CLI limitation, **not a claim that the OFT library fundamentally
cannot read Quint comments**. A Java harness/API wrapper would be an adapter and
was deliberately not developed. Renaming to a known suffix, a duplicated proxy,
SpecObject hand-maintained links or a plugin would mask the direct-artifact test.
SpecObject export is used for evidence only, not as a substitute input model.

## Limits, operational findings and follow-up

1. OFT checks IDs, requested types and revision-qualified coverage, not meaning.
   Current descriptions appear in reports but no prior contents, Git diff or
   fingerprints are consulted. Manually incremented revisions cause review alarms,
   including cosmetic changes; unchanged revisions can hide contradictory edits.
2. Link direction does not prevent bidirectional navigation, but defect propagation
   and complete change-impact analysis are different. TC-04/08/12 are concrete
   counterexamples to treating every `ok` item as semantically unaffected.
3. Native Gherkin support imports scenario IDs, titles and steps. This experiment
   performs syntax parsing only: no step definitions or application functionality
   are implemented. Quint typechecking is not invariant proof, and neither tool
   compares model meaning to natural language. The `bounded` predicate is defined,
   not mechanically proved universally or connected to an implementation.
4. Help advertises lowercase `black-and-white`; the actual CLI rejects it (exit 2)
   and requires `BLACK_AND_WHITE`. `ALL` is used for verbosity. `--version` also
   failed during exploration; `help` reports the pinned version correctly.
5. The initial GitHub releases/tree API requests returned HTTP 403. The experiment
   instead used the exact 4.10.0 Maven JAR and raw/tagged upstream docs/source
   archive. No assertion is made that this was the latest available release.
6. `npm ci --ignore-scripts` succeeds but `npm audit --json` reports **one high
   transitive `tar` vulnerability** in the pinned Quint toolchain; see full audit
   in setup receipts. No silent dependency override was made. Only local authored
   files are typechecked, no Quint backend fetching/archive extraction is invoked,
   and no application/runtime dependency is introduced. Reassess/upgrade before
   wider use; this is a tooling limitation, not a security certification.
7. Optional IDE consumers were not installed or tested. CLI text, HTML and exported
   source locations are sufficient for this evidence. Exported `approved` is OFT's
   default metadata, not human acceptance of the experimental artifacts.
8. Reproduce in a clean checkout, then investigate supported nonstandard-extension
   configuration and any maintained interchange format with upstream. The 4.10.0
   lifecycle docs plan deprecation/removal of SpecObject; do not make a new
   methodology depend on this export format without checking its replacement.

Recommendation and conceptual minimal-alternative comparison belong in the
framework experiment record, not in this concrete functional baseline.
