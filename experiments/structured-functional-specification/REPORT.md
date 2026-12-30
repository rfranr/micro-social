# Structured functional specification — evaluation only
Four artifacts, 80 authored lines; baseline `94e0f99` unchanged. Reuses the prior StrictDoc experiment's configuration approach; no adoption decision.

## Reproduce
Tested: Linux, Python 3.14.4, StrictDoc 0.33.1, cel-python 0.5.0, gherkin-official 43.1.2, PyYAML 6.0.3. Run from this directory; install and export only to temporary storage:
```sh
T=$(mktemp -d)
python3 -m venv --without-pip "$T/venv"
curl -fsSL https://bootstrap.pypa.io/get-pip.py -o "$T/get-pip.py"
"$T/venv/bin/python" "$T/get-pip.py"
export PATH="$T/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
python -m pip install strictdoc==0.33.1 cel-python==0.5.0 gherkin-official==43.1.2 PyYAML==6.0.3
python -c 'from pathlib import Path; from gherkin.parser import Parser; print(len(Parser().parse(Path("capabilities.feature").read_text())["feature"]["children"]))'
EXPR=$(python -c 'import yaml; print(yaml.safe_load(open("capabilities.yaml"))["constraint"])')
python -m celpy -d state "$EXPR" <<'JSON'
{"local_before":["chat","map"],"local":["chat","map"],"parent_effective":["chat"],"effective":["chat"]}
{"local_before":["chat","map"],"local":["chat","map"],"parent_effective":["chat"],"effective":["chat","map"]}
JSON
strictdoc export . --output-dir "$T/export" --no-parallelization
```
Expected: scenario count `2`, CEL `true` then `false`, export exit `0` (all observed). CEL false is a constraint violation, not a syntax error; the default CLI exit status does not distinguish it.
Open `$T/export/html/structured-functional-specification/requirements.md.html`; follow source-range links and requirement backlinks in `_source_files/capabilities.{feature,yaml}.html`.

## Evaluation questions
1. **Gherkin: useful.** Concrete grandparent suspension and restoration expose time, hierarchy and retained configuration, rather than paraphrasing the requirements. Scenarios are parsed, not executed.
2. **YAML + CEL: useful.** A quantified, set-equivalent intersection postcondition plus preservation applies to arbitrary capability names and selections, beyond chat/map examples; it checks proposed states rather than computing them.
3. **Existing CEL evaluator: yes.** The above valid suspension passes; ineffective map activation fails. Additional evaluated cases: erasing map from local configuration → false; restoring parent and child map → true; restoring parent map but omitting effective child map → false.
4. **Direct bidirectional traceability: yes.** Eight relationships (four IDs × two artifacts); generated HTML forward hrefs, native range metadata and matching requirement anchors/backlinks checked. RN-009 targets feature lines 3–23 and YAML lines 9–19. No browser click test.
5. **Complementary, with costs.** Scenarios communicate observable transitions; CEL makes the general intersection and preservation constraints explicit. Repeated intent is useful here; copied baseline text and 16 marker lines require synchronized maintenance.

## Validation boundaries and limitations
**Syntax:** official Gherkin parser accepted two scenarios; PyYAML loaded the scalar; CEL compiled and evaluated it. No YAML schema or static CEL type validation was added.
**Expression evaluation:** five supplied node-transition cases, not exhaustive verification, hierarchy traversal or application tests. Inputs must identify an actual parent's effective set in a valid hierarchy; apply the postcondition at every non-root node. Root behavior is a documented assumption from `domain/policies.md`.
**Traceability:** native language-agnostic ranges work, not Gherkin-step/YAML-key semantics. Markers must close in reverse nesting order; the initial same-order closure was rejected. Markdown input remains experimental. DIFF is retained from the prior experiment, not retested here.
**Semantic consistency:** original excerpts matched baseline wording; manual comparison with DD-003 and `domain/policies.md` found no scoped discrepancy. Sample evaluations support, but do not prove, consistency; no automatic Gherkin↔CEL/baseline synchronization exists.
The cel-python 0.5.0 console entry point failed (`ModuleNotFoundError: cel_python`); its existing `python -m celpy` CLI worked. Temporary package installation was sufficient; no custom parser, evaluator, binding, adapter or infrastructure was built.
Readability: Gherkin is approachable; CEL's two membership directions are less obvious than mathematical intersection. Expressivity: examples show transitions, CEL constrains arbitrary sets; neither checks hierarchy shape here. Maintenance: modest at this size, but three descriptions and native annotations can drift; semantic changes require human review.
**Recommendation: use both for this bounded modeling experiment**, pending human review; keep examples sparse and rules general. Do not adopt a runtime/tooling ecosystem or change framework methodology on this evidence.
Native syntax reference: StrictDoc [user guide](https://strictdoc.readthedocs.io/en/latest/strictdoc_01_user_guide.html), “Markdown support”, “Language-aware parsing of source code”, “Linking source code to requirements” (range markers), and “Include/exclude source files paths”.
