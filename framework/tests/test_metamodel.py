"""Integration probes against the native parser plus complementary M2 rules."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GRAMMAR = ROOT / "framework/metamodel/traceability.gra.md"
CONSTRAINTS = ROOT / "framework/metamodel/constraints.yaml"

FIXTURE = """# Fixture

**Grammar**: @traceability

## Requirement

**Type**: FUNCTIONAL_REQUIREMENT \\
**UID**: RF-TEST \\
**Status**: Accepted
**Relations**:
- **Type**: `Parent` \\
  **ID**: `DC-TEST` \\
  **Role**: `Decision basis`

Fixture requirement.
"""

CONCEPT = """# Definitions

**Grammar**: @traceability

## Concept

**Type**: DOMAIN_CONCEPT \\
**UID**: DC-TEST

Fixture concept.
"""

DECISION = CONCEPT.replace("DOMAIN_CONCEPT \\\n**UID**: DC-TEST",
                           "DOMAIN_DECISION \\\n**UID**: DC-TEST \\\n**Status**: Accepted")


class MetamodelTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name)
        (self.project / "traceability.gra.md").write_bytes(GRAMMAR.read_bytes())
        (self.project / "strictdoc_config.py").write_text(
            'from strictdoc.api import ProjectConfig\n'
            'def create_config():\n'
            '    return ProjectConfig(grammars={"@traceability": "traceability.gra.md"}, '
            'include_doc_paths=["/traceability.gra.md", "/fixture.md", "/definitions.md"])\n',
            encoding="utf-8",
        )
        (self.project / "fixture.md").write_text(FIXTURE, encoding="utf-8")
        (self.project / "definitions.md").write_text(CONCEPT, encoding="utf-8")
        self.constraints = self.project / "constraints.yaml"
        self.constraints.write_bytes(CONSTRAINTS.read_bytes())

    def run_validator(self):
        return subprocess.run(
            [sys.executable, "-m", "framework.validate", "--project", str(self.project),
             "--constraints", str(self.constraints)],
            capture_output=True, text=True, cwd=ROOT,
        )

    def assert_exit(self, code, message):
        result = self.run_validator()
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, code, output)
        self.assertIn(message, output)

    def test_wrong_target_rejected_and_changing_only_m2_changes_result(self):
        # The role and reference exist, so native StrictDoc accepts this graph.
        self.assert_exit(1, "RF-TEST -> Decision basis -> DC-TEST: "
                            "expected DOMAIN_DECISION, found DOMAIN_CONCEPT")
        rules = yaml.safe_load(self.constraints.read_text())
        rules["relation_targets"]["Decision basis"] = ["DOMAIN_CONCEPT"]
        self.constraints.write_text(yaml.safe_dump(rules))
        self.assert_exit(0, "Metamodel conformance PASS")
        self.constraints.write_bytes(CONSTRAINTS.read_bytes())
        self.assert_exit(1, "MM-TARGET:")

    def test_valid_target_cross_document(self):
        (self.project / "definitions.md").write_text(DECISION, encoding="utf-8")
        self.assert_exit(0, "2 nodes, 1 document relations")

    def test_open_question_and_incomplete_relation_coverage_allowed(self):
        (self.project / "fixture.md").write_text(
            "# Fixture\n\n**Grammar**: @traceability\n\n"
            "## Question\n\n**Type**: OPEN_QUESTION \\\n**UID**: OQ-TEST\n\n"
            "What is the intended behavior?\n"
        )
        self.assert_exit(0, "2 nodes, 0 document relations")

    def test_configuration_rejects_missing_or_misspelled_roles(self):
        rules = yaml.safe_load(CONSTRAINTS.read_text())
        rules["relation_targets"]["Decision basiz"] = rules["relation_targets"].pop(
            "Decision basis"
        )
        self.constraints.write_text(yaml.safe_dump(rules))
        self.assert_exit(2, "Role mismatch: missing=['Decision basis'], unknown=['Decision basiz']")

    def test_configuration_rejects_unknown_target_types(self):
        rules = yaml.safe_load(CONSTRAINTS.read_text())
        rules["relation_targets"]["Decision basis"] = ["UNKNOWN_TYPE"]
        self.constraints.write_text(yaml.safe_dump(rules))
        self.assert_exit(2, "Decision basis: expected a nonempty list of distinct grammar types")

    def test_configuration_rejects_empty_target_list(self):
        rules = yaml.safe_load(CONSTRAINTS.read_text())
        rules["relation_targets"]["Decision basis"] = []
        self.constraints.write_text(yaml.safe_dump(rules))
        self.assert_exit(2, "Decision basis: expected a nonempty list")

    def test_configuration_rejects_duplicate_key(self):
        with self.constraints.open("a", encoding="utf-8") as file:
            file.write("  Decision basis: [DOMAIN_CONCEPT]\n")
        self.assert_exit(2, "Duplicate constraint key: Decision basis")


class CoreTests(unittest.TestCase):
    def test_core_accepts_a_graph_without_strictdoc_or_framework_artifact_names(self):
        # A fresh interpreter makes the dependency boundary observable.
        result = subprocess.run(
            [sys.executable, "-c", """
import sys
from framework.validation import Model, Relation, validate

model = Model(
    {"A", "B", "C"}, {"connects"}, {"left": "A", "right": "B"},
    [Relation("left", "connects", "right")],
)
assert "strictdoc" not in sys.modules
assert validate(model, {"connects": frozenset({"B"})}) == []
assert validate(model, {"connects": frozenset({"C"})}) == [
    "left -> connects -> right: expected C, found B"
]
assert "strictdoc" not in sys.modules
"""], cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class NativeGrammarTests(unittest.TestCase):
    def test_typed_grammar_rejects_malformed_nodes(self):
        grammar = GRAMMAR.read_text(encoding="utf-8")
        valid = (
            "# Fixture\n\n**Grammar**: @traceability\n\n"
            "## A functional obligation\n\n"
            "**Type**: FUNCTIONAL_REQUIREMENT \\\n"
            "**UID**: RF-TEST \\\n"
            "**Status**: Accepted\n\n"
            "The system shall accept a valid request.\n"
        )
        cases = {
            "valid": (valid, True),
            "missing UID": (valid.replace("**UID**: RF-TEST \\\n", ""), False),
            "missing status": (valid.replace("**Status**: Accepted", ""), False),
            "untyped node": (valid.replace("**Type**: FUNCTIONAL_REQUIREMENT \\\n", ""), False),
            "unknown field": (
                valid.replace("**Status**: Accepted", "**Status**: Accepted \\\n**Implementation**: leaked"),
                False,
            ),
            "wrong role": (
                valid.replace(
                    "**Status**: Accepted\n\n",
                    "**Status**: Accepted\n**Relations**:\n"
                    "- **Type**: `Parent` \\\n"
                    "  **ID**: `DD-TEST` \\\n"
                    "  **Role**: `Illustrates`\n\n",
                ) + "\n## Decision\n\n**Type**: DOMAIN_DECISION \\\n**UID**: DD-TEST \\\n"
                    "**Status**: Accepted\n\nDecide the contract.\n",
                False,
            ),
        }
        for name, (document, expected) in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "traceability.gra.md").write_text(grammar, encoding="utf-8")
                (root / "fixture.md").write_text(document, encoding="utf-8")
                (root / "strictdoc_config.py").write_text(
                    'from strictdoc.core.project_config import ProjectConfig\n'
                    'def create_config():\n'
                    '    return ProjectConfig(grammars={"@traceability": "traceability.gra.md"})\n',
                    encoding="utf-8",
                )
                result = subprocess.run(
                    [str(Path(sys.executable).with_name("strictdoc")), "export", ".",
                     "--output-dir", str(root / "output"), "--no-parallelization"],
                    cwd=root, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode == 0, expected,
                                 result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
