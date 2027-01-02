"""Black-box LSP/stdio tests, NOT VS Code integration tests. No test dependencies."""

import json
from pathlib import Path
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

SERVER = Path(__file__).with_name("server.py")
REPOSITORY = SERVER.parents[2]
UID = re.compile(r"\*\*UID\*\*:\s*([A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)")
RELATION = re.compile(r"@relation\(\s*([A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)(?=\s*[,\)])")


class ProtocolClient:
    def __init__(self, command=None, cwd=None):
        # Normally an unrelated cwd: root must come from initialize.
        self.process = subprocess.Popen(
            command or [sys.executable, str(SERVER)], cwd=cwd or tempfile.gettempdir(),
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        self.messages = queue.Queue()
        self.sequence = 0
        threading.Thread(target=self.read_messages, daemon=True).start()

    def read_messages(self):
        try:
            while True:
                headers = {}
                while line := self.process.stdout.readline():
                    if line == b"\r\n":
                        break
                    key, value = line.decode("ascii").split(":", 1)
                    headers[key.lower()] = value.strip()
                if not headers:
                    return
                payload = self.process.stdout.read(int(headers["content-length"]))
                self.messages.put(json.loads(payload))
        except Exception as error:
            self.messages.put(error)

    def send(self, method, params=None, request_id=None):
        message = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            message["params"] = params
        if request_id is not None:
            message["id"] = request_id
        body = json.dumps(message).encode("utf-8")
        self.process.stdin.write(f"Content-Length: {len(body)}\r\n\r\n".encode() + body)
        self.process.stdin.flush()

    def request(self, method, params=None):
        self.sequence += 1
        self.send(method, params, self.sequence)
        while True:
            message = self.messages.get(timeout=10)
            if isinstance(message, Exception):
                raise message
            if message.get("id") == self.sequence:
                if "error" in message:
                    raise AssertionError(message["error"])
                return message["result"]

    def close(self):
        try:
            self.request("shutdown")
            self.send("exit")
            self.process.wait(timeout=10)
            if self.process.returncode:
                raise AssertionError(self.process.stderr.read().decode())
        finally:
            if self.process.poll() is None:
                self.process.kill()
                self.process.wait()
            self.process.stdin.close()
            self.process.stdout.close()
            self.process.stderr.close()


class TraceabilityTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="traceability space-λ-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        for directory in ("model", "implementation", "verification"):
            shutil.copytree(REPOSITORY / directory, self.root / directory,
                            ignore=shutil.ignore_patterns("__pycache__"))
        if self._testMethodName in {"test_project_configuration_launches_over_stdio",
                                    "test_no_workspace_does_not_search_cwd"}:
            config = json.loads((REPOSITORY / ".vscode" / "settings.json").read_text())
            self.client = ProtocolClient(
                [config["glspc.server.command"], *config["glspc.server.commandArguments"]], REPOSITORY
            )
        else:
            self.client = ProtocolClient()
        self.addCleanup(self.client.close)

    def initialize(self, mode="folders"):
        params = {"processId": None, "capabilities": {}}
        if mode == "folders":
            params["workspaceFolders"] = [{"uri": self.root.as_uri(), "name": "micro-social"}]
            params["rootUri"] = Path(tempfile.gettempdir()).as_uri()
        elif mode == "rootUri":
            params["rootUri"] = self.root.as_uri()
        result = self.client.request("initialize", params)
        self.client.send("initialized", {})
        return result["capabilities"]

    def open(self, path, text=None):
        self.client.send("textDocument/didOpen", {"textDocument": {
            "uri": path.as_uri(), "languageId": {
                ".md": "markdown", ".feature": "feature", ".ts": "typescript",
            }.get(path.suffix, "yaml"),
            "version": 1, "text": text if text is not None else path.read_text(),
        }})

    def change(self, path, text):
        self.client.send("textDocument/didChange", {
            "textDocument": {"uri": path.as_uri(), "version": 2},
            "contentChanges": [{"text": text}],
        })

    def params(self, path, uid, text=None, offset=0, occurrence=0):
        text = path.read_text() if text is None else text
        matches = [(number, match) for number, line in enumerate(text.splitlines())
                   for match in re.finditer(re.escape(uid), line)]
        number, match = matches[occurrence]
        prefix = text.splitlines()[number][:match.start() + offset]
        return {"textDocument": {"uri": path.as_uri()}, "position": {
            "line": number, "character": len(prefix.encode("utf-16-le")) // 2,
        }}

    def relation_params(self, path, uid, text=None, occurrence=0, offset=0):
        text = path.read_text() if text is None else text
        matches = [(number, match) for number, line in enumerate(text.splitlines())
                   for match in RELATION.finditer(line) if match[1] == uid]
        number, match = matches[occurrence]
        column = match.start(1) + offset
        prefix = text.splitlines()[number][:column]
        return {"textDocument": {"uri": path.as_uri()}, "position": {
            "line": number, "character": len(prefix.encode("utf-16-le")) // 2,
        }}

    def ask(self, operation, params, include=False):
        params = dict(params)
        if operation == "references":
            params["context"] = {"includeDeclaration": include}
        return self.client.request("textDocument/" + operation, params)

    def assert_location(self, location, uid, texts=None):
        from pygls.uris import to_fs_path
        path = Path(to_fs_path(location["uri"]))
        text = texts[path] if texts and path in texts else path.read_text()
        start, end = location["range"]["start"], location["range"]["end"]
        self.assertEqual(start["line"], end["line"])
        line = text.splitlines()[start["line"]].encode("utf-16-le")
        self.assertEqual(line[start["character"] * 2:end["character"] * 2].decode("utf-16-le"), uid)

    def test_existing_artifacts_all_relations_and_both_reference_directions(self):
        capabilities = self.initialize()
        for name in ("definitionProvider", "referencesProvider", "hoverProvider"):
            self.assertTrue(capabilities[name])
        for name in ("completionProvider", "renameProvider", "documentSymbolProvider"):
            self.assertFalse(capabilities.get(name))
        conformance_sources = list((self.root / "verification" / "conformance").rglob("*.ts"))
        sources = (list((self.root / "model/specification").glob("*.feature"))
                   + list((self.root / "model/specification").glob("*.yaml"))
                   + conformance_sources
                   + list((self.root / "implementation/domain").rglob("*.ts")))
        self.assertTrue(any(source.suffix == ".ts" for source in sources))
        self.assertTrue({"event-removal.cases.ts", "event-removal.test.ts",
                         "ephemeral-context-removal.cases.ts",
                         "ephemeral-context-removal.test.ts", "cel.test.ts"}
                        <= {source.name for source in conformance_sources})
        for source in sources:
            self.open(source)
        ids = sorted({match[1] for source in sources for match in RELATION.finditer(source.read_text())})
        self.assertTrue(ids)
        for uid in ids:
            with self.subTest(uid=uid):
                expected_definitions = []
                for directory in ("model/requirements", "model/decisions"):
                    for path in (self.root / directory).rglob("*.md"):
                        if uid in UID.findall(path.read_text()):
                            expected_definitions.append(path.as_uri())
                expected_references = sum(match[1] == uid for source in sources
                                          for match in RELATION.finditer(source.read_text()))
                queries = [(source, occurrence) for source in sources
                           for occurrence in range(sum(match[1] == uid
                               for match in RELATION.finditer(source.read_text())))]
                for source, occurrence in queries:
                    params = self.relation_params(source, uid, occurrence=occurrence)
                    definitions = self.ask("definition", params)
                    self.assertEqual(sorted(item["uri"] for item in definitions), sorted(expected_definitions))
                    for location in definitions:
                        self.assert_location(location, uid)
                    references = self.ask("references", params)
                    self.assertEqual(len(references), expected_references)
                    for location in references:
                        self.assert_location(location, uid)
                    self.assertEqual(len(self.ask("references", params, True)), expected_references + len(definitions))
                    hover = self.ask("hover", params)
                    self.assertIn(f"**UID**: {uid}", hover["contents"]["value"])
                    self.assertIn("**Status**:", hover["contents"]["value"])
                    declaration_params = {"textDocument": {"uri": definitions[0]["uri"]},
                                          "position": definitions[0]["range"]["start"]}
                    self.assertEqual(self.ask("references", declaration_params), references)

    def test_relation_queries_use_marker_positions_not_ordinary_uid_text(self):
        self.initialize()
        source = self.root / "model/specification" / "relation-position-regression.feature"
        text = ("# @relation(RF-008, scope=range_start)\n"
                "Scenario: RF-008 appears as ordinary prose between markers\n"
                "# @relation(RF-008, scope=range_end)\n")
        source.write_text(text)
        self.open(source, text)
        expected_definition = (self.root / "model/requirements" / "functional.md").as_uri()
        marker_lines = [0, 2]
        for occurrence, line in enumerate(marker_lines):
            params = self.relation_params(source, "RF-008", text, occurrence)
            self.assertEqual(params["position"]["line"], line)
            definitions = self.ask("definition", params)
            self.assertEqual([item["uri"] for item in definitions], [expected_definition])
            references = self.ask("references", params)
            self.assertTrue(any(item["uri"] == source.as_uri() and
                                item["range"]["start"]["line"] == line for item in references))

    def test_hyphens_cursor_boundaries_and_same_line_multiple_references(self):
        self.initialize()
        definition = self.root / "model/requirements" / "new.md"
        definition.write_text("## New\n**UID**: TEST-long-009-X\nExample description.\n")
        source = self.root / "model/specification" / "new.yml"
        text = "# 😀 @relation(TEST-long-009-X, role=a) @relation(TEST-long-009-X)\n"
        self.open(source, text)
        for offset in range(len("TEST-long-009-X")):
            params = self.params(source, "TEST-long-009-X", text, offset)
            self.assertEqual(len(self.ask("definition", params)), 1)
            self.assertEqual(len(self.ask("references", params)), 2)
            self.assertIn("Example description.", self.ask("hover", params)["contents"]["value"])
        params = self.params(source, "TEST-long-009-X", text, occurrence=1)
        for location in self.ask("references", params):
            self.assert_location(location, "TEST-long-009-X", {source: text})
        params = self.params(source, "TEST-long-009-X", text, len("TEST-long-009-X"))
        self.assertEqual(self.ask("definition", params), [])
        self.assertIsNone(self.ask("hover", params))

    def test_unresolved_and_non_annotation_tokens(self):
        self.initialize()
        source = self.root / "model/specification" / "missing.feature"
        text = "# @relation(MISSING-999, scope=range_start)\n# MISSING-999\n# @relation(MISSING-999-extra!, x)\n"
        self.open(source, text)
        params = self.params(source, "MISSING-999", text)
        self.assertEqual(self.ask("definition", params), [])
        self.assertEqual(len(self.ask("references", params)), 1)
        self.assertIn("Unresolved", self.ask("hover", params)["contents"]["value"])
        for occurrence in (1, 2):
            params = self.params(source, "MISSING-999", text, occurrence=occurrence)
            self.assertEqual(self.ask("references", params), [])
            self.assertIsNone(self.ask("hover", params))

    def test_disk_edits_added_duplicate_and_deleted_definitions(self):
        self.initialize()
        source = self.root / "model/specification" / "edit.yaml"
        source.write_text("# @relation(EDIT-001)\n")
        params = self.params(source, "EDIT-001")
        self.assertEqual(self.ask("definition", params), [])
        definition = self.root / "model/requirements" / "edit.md"
        definition.write_text("**UID**: EDIT-001\nBefore\n")
        self.assertEqual(len(self.ask("definition", params)), 1)
        definition.write_text("\n\n**UID**: EDIT-001\nAfter\n")
        self.assertEqual(self.ask("definition", params)[0]["range"]["start"]["line"], 2)
        self.assertIn("After", self.ask("hover", params)["contents"]["value"])
        duplicate = self.root / "model/decisions" / "duplicate.md"
        duplicate.write_text("**UID**: EDIT-001\nDuplicate\n")
        self.assertEqual(len(self.ask("definition", params)), 2)
        self.assertIn("Duplicate", self.ask("hover", params)["contents"]["value"])
        definition.unlink()
        duplicate.unlink()
        self.assertEqual(self.ask("definition", params), [])
        source.unlink()
        self.assertEqual(self.ask("references", params), [])

    def test_unsaved_changes_incremental_changes_and_close_restore_disk(self):
        self.initialize()
        definition = self.root / "model/requirements" / "buffer.md"
        definition.write_text("**UID**: BUFFER-001\nDisk\n")
        source = self.root / "model/specification" / "buffer.yaml"
        source.write_text("# @relation(BUFFER-001)\n")
        self.open(definition)
        self.open(source)
        params = self.params(source, "BUFFER-001")
        self.change(definition, "\n**UID**: BUFFER-001\nUnsaved\n")
        self.assertEqual(self.ask("definition", params)[0]["range"]["start"]["line"], 1)
        self.assertIn("Unsaved", self.ask("hover", params)["contents"]["value"])
        self.client.send("textDocument/didChange", {
            "textDocument": {"uri": definition.as_uri(), "version": 3},
            "contentChanges": [{"range": {"start": {"line": 1, "character": 9},
                                         "end": {"line": 1, "character": 19}}, "text": "BUFFER-002"}],
        })
        self.assertEqual(self.ask("definition", params), [])
        text = "# @relation(BUFFER-002) @relation(BUFFER-002)\n"
        self.change(source, text)
        params = self.params(source, "BUFFER-002", text)
        self.assertEqual(len(self.ask("definition", params)), 1)
        self.assertEqual(len(self.ask("references", params)), 2)
        for path in (definition, source):
            self.client.send("textDocument/didClose", {"textDocument": {"uri": path.as_uri()}})
        self.assertEqual(len(self.ask("definition", self.params(source, "BUFFER-001"))), 1)

    def test_scope_and_symlink_escape(self):
        self.initialize()
        ignored = self.root / "implementation/domain"
        ignored.mkdir(exist_ok=True)
        (ignored / "outside.md").write_text("**UID**: OUTSIDE-001\n")
        (self.root / "model/specification" / "not-authoritative.md").write_text("**UID**: OUTSIDE-001\n")
        source = self.root / "model/specification" / "scope.yaml"
        source.write_text("# @relation(OUTSIDE-001)\n")
        params = self.params(source, "OUTSIDE-001")
        self.open(ignored / "outside.md")
        self.assertEqual(self.ask("definition", params), [])
        self.assertIsNone(self.ask("hover", self.params(ignored / "outside.md", "OUTSIDE-001")))
        with tempfile.TemporaryDirectory() as external:
            outside = Path(external) / "escape.md"
            outside.write_text("**UID**: OUTSIDE-001\n")
            (self.root / "model/requirements" / "escape.md").symlink_to(outside)
            self.assertEqual(self.ask("definition", params), [])
            self.open(outside)
            self.assertIsNone(self.ask("hover", self.params(outside, "OUTSIDE-001")))

    def test_nested_typescript_disk_and_unsaved_bidirectional_navigation(self):
        self.initialize()
        directory = self.root / "implementation/domain" / "nested"
        directory.mkdir()
        source = directory / "model.ts"
        text = "// 😀 @relation(RN-009)\nexport type Model = unknown;\n"
        source.write_text(text)
        params = self.params(source, "RN-009")
        definitions = self.ask("definition", params)
        self.assertEqual(len(definitions), 1)
        self.assertEqual(definitions[0]["uri"],
                         (self.root / "model/requirements" / "business-rules.md").as_uri())
        self.assert_location(definitions[0], "RN-009")
        declaration_params = {"textDocument": {"uri": definitions[0]["uri"]},
                              "position": definitions[0]["range"]["start"]}
        locations = [item for item in self.ask("references", declaration_params)
                     if item["uri"] == source.as_uri()]
        self.assertEqual(len(locations), 1)
        self.assert_location(locations[0], "RN-009")

        self.open(source)
        changed = text.replace("RN-009", "RN-012")
        self.change(source, changed)
        self.assertFalse(any(item["uri"] == source.as_uri()
                             for item in self.ask("references", declaration_params)))
        params = self.params(source, "RN-012", changed)
        definitions = self.ask("definition", params)
        self.assertEqual(len(definitions), 1)
        self.assert_location(definitions[0], "RN-012")
        self.assertIn("Ancestor restrictions suspend", self.ask("hover", params)["contents"]["value"])
        declaration_params = {"textDocument": {"uri": definitions[0]["uri"]},
                              "position": definitions[0]["range"]["start"]}
        locations = [item for item in self.ask("references", declaration_params)
                     if item["uri"] == source.as_uri()]
        self.assertEqual(len(locations), 1)
        self.assert_location(locations[0], "RN-012", {source: changed})
        self.client.send("textDocument/didClose", {"textDocument": {"uri": source.as_uri()}})
        self.assertTrue(self.ask("definition", self.params(source, "RN-009")))
        source.unlink()
        self.assertEqual(self.ask("references", self.params(source, "RN-009", text)), [])

    def test_project_configuration_launches_over_stdio(self):
        config = json.loads((REPOSITORY / ".vscode" / "settings.json").read_text())
        self.assertEqual(set(config["glspc.server.languageId"]),
                         {"markdown", "feature", "yaml", "typescript"})
        self.initialize()
        for path in (self.root / "model/specification" / "capabilities.feature",
                     self.root / "model/specification" / "capabilities.yaml",
                     self.root / "implementation/domain" / "capabilities.ts"):
            uid = RELATION.search(path.read_text())[1]
            self.open(path)
            self.assertTrue(self.ask("definition", self.params(path, uid)))

    def test_root_uri_fallback(self):
        self.initialize("rootUri")
        path = self.root / "model/specification" / "capabilities.yaml"
        uid = RELATION.search(path.read_text())[1]
        self.assertTrue(self.ask("definition", self.params(path, uid)))

    def test_no_workspace_does_not_search_cwd(self):
        self.initialize("none")
        path = self.root / "model/specification" / "capabilities.feature"
        uid = RELATION.search(path.read_text())[1]
        params = self.params(path, uid)
        self.assertEqual(self.ask("definition", params), [])
        self.assertEqual(self.ask("references", params), [])
        self.assertIsNone(self.ask("hover", params))


if __name__ == "__main__":
    unittest.main()
