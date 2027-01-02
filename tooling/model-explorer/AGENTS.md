# Implement the read-only Model Explorer (iteration 2)

## Goal

Make the actual functional graph understandable and navigable by a human. It is a view of M1, not a separately maintained diagram or model.

Read [tooling overview](../README.md) and [CLI instructions](../model-cli/AGENTS.md). Start only when the CLI's export contract is implemented and reviewed. Read its final README and use its actual schema; if it differs from the planned v1 contract, resolve that difference before proceeding. No changes to the functional model, metamodel, or existing LSP.

## First slice

Build the simplest usable local, read-only browser viewer. Prefer a static HTML view using Cytoscape.js for interactive layout; justify and pin any new dependency locally to this tool. No server/API, framework-wide JS dependency, database or build system unless demonstrably needed. Avoid external CDN runtime dependencies. Generate/load JSON through the CLI; do not parse StrictDoc or include hand-authored product nodes or links.

Required behavior:

- Load an actual export and report its scope, node count, edge count and schema version. Reject unsupported/malformed data instead of misleading the user.
- Provide search by UID/title, a type filter, a role filter, and a focus mode showing a selected node's neighborhood (one hop by default, expandable). Keep the full graph available on demand; don't start with an unreadable hairball.
- Display directional edges and their actual role labels; distinguish node types by color and labels. Allow zoom/pan, selection, and return to the previous focus.
- On selection, show UID/type/title and available authored fields, source path, and navigable incoming/outgoing neighbors; provide a source-file link when practical and document the behavior otherwise.
- Add a list/tree grouped by actual artifact type for alternative navigation. This is a presentation grouping, not a domain containment relation. Do not infer a hierarchy from arbitrary Parent edges, filenames, or UID prefixes. Actual document nesting is a future enhancement if it is explicitly exported by the adapter.
- Render isolated nodes, empty filters and multiple different roles between two nodes correctly. Never treat a link as proof of test coverage. Source/test evidence and M2 graph visualization remain out of scope for this first slice.

## Verification and delivery

- Supply one reproducible command/workflow to generate and open the viewer using the current project; refresh after editing by rerunning the export.
- Test data loading, filtering, neighborhood navigation and source metadata with a small synthetic fixture and a real CLI export. Verify that displayed nodes/edges reflect export data and that filtering never invents links.
- Open the actual viewer and inspect search, focus/navigation, direction labels, zoom and details; document browser checks or report any untested manual checks honestly.
- Run the CLI regression tests and `npm run verify`; document commands, results, new dependencies and known limitations.
- Keep generated exports/build output uncommitted. Submit a separate PR. No redesign of M2 or editing functionality until a real functional iteration demonstrates value.
