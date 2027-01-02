# Model Explorer — iteration 2

A local, read-only view of the [Model CLI's version 1 document graph export](../model-cli/README.md#export-contract-version-1). It does not read StrictDoc files to construct the graph.

## Open and refresh

From the repository root, with the project's pinned Python environment installed:

```sh
npm ci --prefix tooling/model-explorer
mkdir -p build/model-explorer
PYTHONPATH=. .venv/bin/python tooling/model-cli/main.py --project . export > build/model-explorer/document-graph.json
```

Open `tooling/model-explorer/index.html` directly in a browser (for example, `xdg-open tooling/model-explorer/index.html`). In **CLI export**, choose `build/model-explorer/document-graph.json`. After editing the model, rerun the export command and choose the file again. Nothing is uploaded; no server or build step is needed. Generated JSON and installed dependencies are ignored by Git.

## Navigate

- Start from the artifact list, grouped by the exported types, not by containment. Search matches UID and title, case-insensitively. Select an artifact for a one-hop view and details. To see the unfiltered neighborhood after searching, clear the search box.
- **Expand one hop** traverses incoming and outgoing links. Edges between visible nodes retain their authored direction and role. Search and type limit the eligible nodes, but the focus stays visible. Role limits traversal and drawn edges, not the artifact list or the details panel's complete neighbor links.
- Select a graph node or a neighbor in the details panel to refocus. **Previous view** restores the prior selection and depth using the current filters. **Full graph** shows all matching nodes and edges; clear filters for the entire export. Use **Fit graph**, scroll to zoom, or drag the background to pan. Labels may overlap in dense views; use focus or filters to narrow them down.
- The source link opens the local document file, resolved relative to this repository's root. The browser may display or download it according to local settings. For an export from a different checkout/project, the displayed path is still project-relative, but the link is not portable. The CLI does not export line numbers or anchors for these links.

The viewer rejects unsupported scope/version, malformed records, duplicate UIDs/edges and dangling endpoints. It does not apply metamodel conformance rules, infer document nesting, visualize M2, or establish test coverage. Source/test evidence is outside the export contract.

## Dependency and verification

Cytoscape.js **3.35.1** (MIT) is pinned in this tool's own package and lockfile. It supplies interactive graph layout, labeled directed edges, and pan/zoom without a framework, CDN or local server. Node's built-in test runner is used for tests.

| From the repository root | Result |
| --- | --- |
| `node --test tooling/model-explorer/graph.test.cjs` | Pass: 3 tests covering a synthetic fixture and a fresh CLI export |
| `PYTHONPATH=. .venv/bin/python -m unittest discover -s framework/tests -p test_query.py` | Pass: 4 core query tests |
| `PYTHONPATH=. .venv/bin/python -m unittest discover -s tooling/model-cli` | Pass: 4 CLI tests |
| `npm run verify` | Pass: existing conformance, behavior, specification, typecheck and traceability checks; no gate changed |

Opened the local page in headless Firefox 161 via WebDriver and loaded the real export (113 nodes, 149 edges). Checked search, one-hop focus, expansion, neighbor navigation, previous view, full-graph counts and authored details. Inspected a screenshot of the focus view for arrow direction and role labels. Pan and zoom were exercised through Cytoscape's browser API; manual pointer/touch gestures and other browsers were not checked.
