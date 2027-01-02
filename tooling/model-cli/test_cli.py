import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from framework.adapters.strictdoc import read_model
from framework.validation import load_constraints

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "tooling/model-cli/main.py"
M2 = ROOT / "framework/metamodel"


def run_cli(*args, project=ROOT, options=()):
    return subprocess.run([sys.executable, str(CLI), "--project", str(project), *options, *args],
                          cwd=ROOT, capture_output=True, text=True, timeout=30)


class CliTests(unittest.TestCase):
    def result(self, *args, **kwargs):
        process = run_cli(*args, **kwargs)
        self.assertEqual(process.returncode, 0, process.stderr)
        return json.loads(process.stdout)

    def assert_error(self, code, message, *args, **kwargs):
        process = run_cli(*args, **kwargs)
        self.assertEqual(process.returncode, code, process.stderr)
        self.assertEqual(process.stdout, "")
        self.assertIn(message, process.stderr)

    def test_real_project_export_matches_existing_adapter(self):
        model = read_model(ROOT)
        graph = self.result("export")
        self.assertEqual((graph["schema_version"], graph["scope"]), (1, "document_graph"))
        self.assertEqual(graph["types"], sorted(model.types))
        self.assertEqual(graph["roles"], sorted(model.roles))
        self.assertEqual([(n["uid"], n["type"]) for n in graph["nodes"]],
                         sorted(model.nodes.items()))
        self.assertEqual([(e["source"], e["role"], e["target"]) for e in graph["edges"]],
                         sorted((e.source, e.role, e.target) for e in model.relations))
        self.assertEqual(self.result("types"), {"types": graph["types"]})
        self.assertIn("SECTION", graph["types"])
        self.assertIn("TEXT", graph["types"])
        self.assertEqual(self.result("list", "--type", "FUNCTIONAL_REQUIREMENT")["nodes"], [
            {k: n[k] for k in ("uid", "type", "title")} for n in graph["nodes"]
            if n["type"] == "FUNCTIONAL_REQUIREMENT"
        ])
        nodes = {n["uid"]: n for n in graph["nodes"]}
        known = self.result("show", "RF-001")
        self.assertEqual(known["type"], "FUNCTIONAL_REQUIREMENT")
        self.assertEqual(known["title"], "RF-001")
        self.assertEqual(known["path"], "model/requirements/functional.md")
        self.assertEqual(known["fields"]["STATUS"], "Accepted")
        self.assertTrue(known["fields"]["STATEMENT"].startswith("Support persistent thematic communities."))
        edge = {"source": "RF-001", "role": "Decision basis", "target": "DD-001"}
        self.assertIn(edge, known["outgoing"])
        self.assertNotEqual(known["path"], nodes["DD-001"]["path"])
        self.assertIn(edge, self.result("neighbors", "DD-001", "--direction", "incoming",
                                        "--role", "Decision basis")["incoming"])
        self.assertEqual(self.result("validate"), {"valid": True})

    def test_real_project_schema(self):
        rules = load_constraints(M2 / "constraints.yaml", read_model(ROOT))
        schema = self.result("schema", "FUNCTIONAL_REQUIREMENT")
        self.assertEqual(schema["type"], "FUNCTIONAL_REQUIREMENT")
        self.assertEqual({field["name"]: field["required"] for field in schema["fields"]}, {
            "UID": True, "TITLE": True, "STATEMENT": True, "STATUS": True,
            "FIT_CRITERION": False, "RATIONALE": False,
        })
        self.assertEqual(schema["relations"], [
            {"role": role, "target_types": sorted(rules[role])}
            for role in ("Concerns concept", "Decision basis", "Governing rule", "Open issue", "Vision basis")
        ])

    def test_invalid_queries(self):
        for args, message in [
            (("show", "missing"), "Unknown UID"),
            (("list", "--type", "missing"), "Unknown type"),
            (("schema", "missing"), "Unknown type"),
            (("neighbors", "RF-001", "--role", "decision basis"), "Unknown role"),
            (("trace", "RF-001", "--depth", "-1"), "nonnegative"),
            (("trace", "RF-001", "--depth", "abc"), "invalid int value"),
        ]:
            with self.subTest(args=args):
                self.assert_error(2, message, *args)

    def test_incomplete_fixture_and_parallel_roles(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "traceability.gra.md").write_bytes((M2 / "traceability.gra.md").read_bytes())
            (project / "strictdoc_config.py").write_text(
                'from strictdoc.api import ProjectConfig\n'
                'def create_config():\n'
                '    return ProjectConfig(grammars={"@traceability": "traceability.gra.md"}, '
                'include_doc_paths=["/traceability.gra.md", "/scenario.md", "/contract.md"])\n',
                encoding="utf-8",
            )
            header = "# Fixture\n\n**Grammar**: @traceability\n\n"
            (project / "scenario.md").write_text(header + """## Example

**Type**: SCENARIO \\
**UID**: unrelated-id
**Relations**:
- **Type**: `Parent` \\
  **ID**: `second-id` \\
  **Role**: `Illustrates`
- **Type**: `Parent` \\
  **ID**: `second-id` \\
  **Role**: `Uses observations from`

A candidate example.
""", encoding="utf-8")
            contract = header + """## Target

**Type**: CONTRACT \\
**UID**: second-id

An unrefined contract.
"""
            (project / "contract.md").write_text(contract, encoding="utf-8")
            (project / "excluded.md").write_text(contract.replace("second-id", "excluded-id"),
                                                 encoding="utf-8")
            expected = [{"source": "unrelated-id", "role": role, "target": "second-id"}
                        for role in ("Illustrates", "Uses observations from")]
            self.assertEqual(self.result("validate", project=project), {"valid": True})
            self.assertEqual(self.result("list", "--type", "ACTOR", project=project), {"nodes": []})
            export = self.result("export", project=project)
            self.assertEqual(export["edges"], expected)
            self.assertEqual([node["uid"] for node in export["nodes"]], ["second-id", "unrelated-id"])
            trace = self.result("trace", "second-id", "--depth", "1", "--direction", "incoming",
                                project=project)
            self.assertEqual(trace["edges"], expected)
            self.assertEqual(trace["nodes"], [{"uid": "second-id", "distance": 0},
                                              {"uid": "unrelated-id", "distance": 1}])
            self.assert_error(2, "No StrictDoc project configuration", "export", project=project / "absent")
            self.assert_error(2, "missing.yaml", "export", project=project,
                              options=("--constraints", str(project / "missing.yaml")))
            (project / "contract.md").write_text(contract.replace("CONTRACT", "OPEN_QUESTION"), encoding="utf-8")
            self.assert_error(1, "MM-TARGET:", "validate", project=project)
            (project / "contract.md").write_text(contract.replace("second-id", "other-id"), encoding="utf-8")
            self.assert_error(1, "second-id", "export", project=project)
