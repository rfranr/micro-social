# Experimental progress / resume record

## 2026-12-30 — Scope and baseline

- Read available repository AGENTS guidance, READMEs, framework methodology,
  progress/changelog/experiment records, functional requirements, rules, scenarios,
  policies, conceptual model, relationships, DD-003 and unresolved questions.
  Consulted beyond-codegen README/progress as read-only context.
- All three initial working trees were clean. `git ls-remote --symref origin HEAD
  refs/heads/main ...` confirmed remote defaults and baseline commits matched
  local `main`; both requested experiment branch names were absent remotely and
  locally. Created new branches without overwrite/reset.
- micro-social baseline: `94e0f998ca3de3f300a056b5636c6b7f05609b5f`.
  Framework baseline: `e1c1fe051cc079e6ba12de08b0be21feedff60fe`.
  Read-only beyond-codegen remained at `4fec99be9cc0cedfd77560a2e4bd597e5822f281`.
- Isolated all concrete work here; did not alter approved functional/domain files,
  architecture, methodology, open questions or application implementation.

## 2026-12-30 — Executed evaluation

- Fixture/runner commit: `aee29070df825fd3fdcaf86c5016e1dcf8fa75a2`.
- Downloaded checksum-pinned OFT 4.10.0 and local Zulu JRE. Re-extracted JRE through
  setup script; clean npm installation with lockfile and lifecycle scripts disabled.
- Executed 33 checked tool commands successfully, including expected failure exits.
  All TC-01–12 have documented outcomes in RESULTS.md, including negative findings.
- Stored exact setup/audit/test receipts and native reports under evidence/;
  regenerated mutation copies/reports remain ignored under output/.
- Supported profile: 7 items, no coverage defects. Full profile: 7 items,
  3 direct/1 transitive defects because `.qnt` imports zero items. This limitation
  was not compensated with a plugin, renamed proxy, intermediate source or adapter.
- No same-revision content-change diagnosis, semantic comparison or mandatory
  upward-origin enforcement was observed. Manual revision checking and recursive
  coverage-health diagnostics were observed. One high npm transitive tooling
  vulnerability is explicitly retained in audit evidence.
- Git had no configured identity. Commits use command-scoped
  `Coding Agent <coding-agent@localhost>` without changing global configuration.
- Framework evaluation links the concrete evidence commit. No adoption, methodology
  amendment, functional acceptance or merge is implied by these experimental commits.

## Reproduction / handoff

Run `python3 setup.py && npm ci --ignore-scripts && python3 run.py` here.
Read README.md, RESULTS.md and evidence/commands.json before interpreting passes.
Future runs write output/, not historical evidence/. Updating the evidence snapshot
is an explicit reviewed documentation change. See remote branch history for the
final evidence commit and the framework experiment for its pinned SHA.
