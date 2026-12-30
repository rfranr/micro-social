# Retained execution evidence

This is an intentional, reviewed historical snapshot, not another specification
source or a build cache. `run.py` regenerates reports in ignored `output/`;
it does not overwrite this evidence. Inputs and mutations are reproducible from
`../artifacts/` and `../run.py`.

- `setup-commands.json`: exact installation, dependency-audit and runner commands,
  exits, stdout and stderr. Audit data reflects the registry at execution time.
- `commands.json`: exact 33 tool invocations with raw exits/stdout/stderr, including
  observed versions and complete locked dependency tree. Working directory:
  `micro-social/experiments/openfasttrace/`; all command paths are relative to it.
- `baseline-*.txt`, `TC-*.txt`: native reports extracted verbatim from those runs.
- `navigation.html`: OFT's supported-profile, self-contained navigable report.
- `origins.xml`: OFT native export of current inputs with source paths/lines,
  revisions, needs and provides-coverage links. No imported model objects.

Expected negative exits are not unexpected runner failures. JSON receipts are the
command/output authority; result interpretation is in ../RESULTS.md. Timings in
npm installation output and advisory data may change on later reproductions.
