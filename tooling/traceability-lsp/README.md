# Traceability LSP proof of concept

A small Python/pygls server over standard LSP stdio. Only definition, references and hover are implemented; pygls supplies initialization, document synchronization and shutdown. No StrictDoc integration or workflow changes, generated HTML, index, database, HTTP service, watchers or custom VS Code extension.

## One-time installation

Tested server environment: Linux x86_64, Python 3.14.4. Requires an existing Python **3.10+** installation with `venv` and pip support. From the repository root:

```sh
python3 -m venv tooling/traceability-lsp/.venv
tooling/traceability-lsp/.venv/bin/python -m pip install -r tooling/traceability-lsp/requirements.txt
tooling/traceability-lsp/.venv/bin/python -m pip check
```

This explicitly installs five pinned Python packages into the tooling-only, Git-ignored virtualenv. Do not reuse the application/StrictDoc `.venv`. Nothing installs Python globally, changes PATH or shell initialization, bootstraps pip from the network, or downloads a server at editor startup. If Python/venv support is absent, provision it explicitly rather than adding an automatic bootstrap.

After reading the [client review](#generic-client-review), install **Generic LSP Client (v2), `zsol.vscode-glspc`, version 0.2.1** through VS Code Extensions (use **Install Another Version** if needed). Keep the existing `dev800.cucumber` extension for the `feature` language ID. VS Code's built-in YAML and Markdown language IDs are also configured. The project recommendations do not automatically install extensions or pin their versions.

Open this repository root as a **single folder** in a trusted VS Code window. For WSL, use **Reopen Folder in WSL** and install the client in that WSL extension host: a Windows-local extension host cannot launch this Linux virtualenv. The committed `.vscode/settings.json` targets Linux/macOS paths. A native Windows setup would need its own virtualenv and a project-local command pointing at `./tooling/traceability-lsp/.venv/Scripts/python.exe`; that configuration is untested.

Once installed, normal editing needs **no terminal commands, manual server startup or HTML generation**. The client activates automatically on startup and immediately starts the server (even before a supported document opens); it registers providers for `markdown`, `feature`, `yaml` and `typescript`. Open a supported source and use **Go to Definition**, **Find All References**, or hover **on the identifier itself**, including its hyphens. This startup behavior is established by source review, not an executed VS Code integration test. If setup is changed after startup, reload the window. Errors appear in **Output → Generic LSP Client**.

## Source conventions and behavior

- Definitions: standalone `**UID**: RN-009` lines, with an optional trailing Markdown backslash, in `model/requirements/**/*.md` and `model/decisions/**/*.md`.
- References: the first identifier in `@relation(RN-009, ...)` or `@relation(RN-009)` in Gherkin and YAML under `model/specification/`, and TypeScript under `implementation/domain/` and `verification/conformance/`. Start and end annotations are separate reference locations. StrictDoc uses the same markers but applies its own export allowlist and renders recognized start/end pairs as ranges, so its HTML links are not a count of LSP reference locations.
- IDs are case-sensitive alphanumeric segments separated by hyphens, with no fixed prefix, number or length. Only these marked occurrences are selectable; headings, prose IDs and other annotation arguments are not links.
- Definition returns all matching declarations. References returns every matching annotation, adding declarations only when LSP `includeDeclaration` is true. Unresolved annotations still have references, return an empty definition list, and show an explicit unresolved hover. Ordinary text returns no hover.
- Hover shows the declaration's source-relative path and its text up to the next Markdown heading or UID line, including status and description. Plain text avoids interpreting source Markdown as active links. Duplicate declarations are all returned/shown; no arbitrary winner is chosen.
- The first `initialize.workspaceFolders` folder is the root, with `rootUri` as fallback. No root means no search; cwd is never used as a fallback. Only `model/requirements/`, `model/decisions/`, `implementation/domain/` and `model/specification/` plus `verification/conformance/` are searched, with the file-type restrictions above. Resolved paths outside the allowed scope, including escaping symlinks, are excluded.
- Each request rescans sources. Open synchronized buffers override disk, including new unsaved files; closing a buffer restores disk truth. Unopened disk edits, additions and deletions appear on the next request. Positions use pygls's negotiated encoding (VS Code's default is UTF-16).

## Generic client review

Reviewed upstream [`zsol/vscode-glspc`](https://github.com/zsol/vscode-glspc) at commit **b1d6feefa6482037d55e352a0781fa1d31f8f504**, package **0.2.1**, specifically `package.json`, `src/extension.ts`, README and the Marketplace VSIX manifest, bundled entry point and source map. The packaged entry source matches that commit after CRLF normalization. VSIX SHA-256: `9453bded8b6dbb20b5b7ad5c1403daba14226c7a55efc0207991b52429816082`. Review artifacts were downloaded into `/tmp`, not installed or added to the repository.

Findings:

- Activation is `onStartupFinished`, not lazy language activation despite the client's README wording. `activate()` calls `startServer()` immediately. Configuration changes restart it.
- It calls Node `spawn(command, arguments, {env, cwd})`, without a shell. `cwd` is the first workspace folder. This supports a relative virtualenv executable and relative server script without PATH modifications or `${workspaceFolder}` substitution (the client does not implement that substitution).
- The child process's stdin/stdout are passed to `vscode-languageclient` (9.x), using standard LSP. Document selectors are configured language IDs. Only one server/first workspace folder is supported by this configuration.
- The VSIX contains a compiled JavaScript bundle, source map, manifest and documentation; no native executables, extension pack/dependencies or server installer. The npm scripts are build/package/lint scripts, with no install/postinstall hook. Installing the prebuilt VSIX uses VS Code's normal extension installation, not an npm build. The reviewed entry point and bundled dependency sources contain no server-download path, shell initialization or PATH modification. Bundled language-client subprocess launch helpers are not a server installer.
- **Installation and activation differ:** installation supplies the extension; activation executes the configured workspace command. There is no explicit workspace-trust check in the reviewed entry source. Treat project-local command settings as executable code: review them and use trusted repositories only. No automatic server binary download occurs, but explicitly installing the extension/Python dependencies naturally requires obtaining those packages.

This is a focused source/package review, not a comprehensive security audit or a guarantee about future extension releases. No custom extension is necessary for this POC.

## Verification

```sh
tooling/traceability-lsp/.venv/bin/python -m unittest discover -s tooling/traceability-lsp -v
```

**Protocol-level results:** eleven passing black-box tests launch real pygls subprocesses and exchange framed JSON-RPC over stdio, including initialization and clean shutdown. Temporary copies of existing micro-social artifacts resolve requirement UIDs bidirectionally from Gherkin, YAML, domain TypeScript and TypeScript under `verification/conformance/`. The all-artifact regression includes the shared RF-007/RF-008 case files and native CEL conformance tests, checking exact ranges, authoritative definitions, hover contents and reverse navigation from declarations. Ordinary UID prose between relation markers is explicitly covered. Additional cases cover:

- Every cursor position in a multi-hyphen ID, same-line repeated references, a preceding emoji (UTF-16), and Unicode/spaces in workspace paths.
- Unknown IDs, malformed/non-annotation tokens, identifier-end cursor boundaries and duplicate definitions.
- Disk creation, line shifts, content edits and deletion; unsaved/full and incremental buffer edits; new unsaved source files; close-to-disk behavior.
- Workspace-folder precedence over rootUri, rootUri fallback, missing root, unrelated cwd, restricted directories and symlink escape.
- The exact executable/arguments from project-local VS Code settings launched from the repository root, still as a protocol test without VS Code.

Run `npm run test:traceability` separately to check the native StrictDoc HTML graph. The LSP protocol suite checks source locations and does not depend on generated HTML.

**Actual VS Code integration: not tested.** Only client source/package and the installed `dev800.cucumber` manifest (`feature` language ID) were inspected. No client installation, automatic activation, provider registration or UI navigation was exercised in an extension host. The available VS Code CLI is Windows-side; the test interpreter is Linux-side.

Manual editor acceptance check after one-time installation:

1. Open the root in the matching Linux/WSL extension host; open `model/specification/capabilities.feature`. Confirm automatic startup in Generic LSP Client output without running a terminal command.
2. Go to Definition on `RN-009`: land on its UID in `model/requirements/business-rules.md`. Hover should show its status and rule text.
3. Find All References from the UID: check that Gherkin, YAML and TypeScript annotations appear (the declaration may also appear, depending on client context). Check `DD-003` resolves to its decision document.
4. In disposable unsaved buffers, edit a UID/reference and insert lines above it. Repeat navigation and hover; undo changes afterward. Check an unresolved annotation returns no definition.

## Limits

This is a synchronous, linear rescan for a small workspace, not a large-repository index. Matching is deliberately textual, not a Markdown/Gherkin/YAML/TypeScript parser; matching annotations in examples/code fences or strings are not distinguished. TypeScript sources are in scope under `implementation/domain/` and `verification/conformance/`. No diagnostics, validation, rename, completion, cancellation-specific handling, dependency links from prose, cross-workspace search, dynamic multi-root management, or feature-to-feature links. Duplicate declarations are visible but not diagnosed. Only UTF-16 was exercised by the tests. Native Windows and real editor behavior remain unverified. StrictDoc remains the separate authoritative validation/export workflow.
