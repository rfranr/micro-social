"""Validate the bounded specification, not an application implementation."""
from pathlib import Path
import re
import unittest

from celpy import Environment, json_to_cel
from gherkin.parser import Parser
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
UIDS = {"RF-014", "RN-009", "RN-012", "DD-003"}


class SpecificationTests(unittest.TestCase):
    def test_gherkin_syntax(self):
        feature = Parser().parse((HERE / "capabilities.feature").read_text())
        scenarios = [child["scenario"] for child in feature["feature"]["children"]]
        self.assertEqual(len(scenarios), 2)
        self.assertTrue(all(len(scenario["steps"]) >= 5 for scenario in scenarios))

    def test_yaml_and_cel_postconditions(self):
        document = yaml.safe_load((HERE / "capabilities.yaml").read_text())
        self.assertEqual(set(document), {"constraint"})
        env = Environment()
        program = env.program(env.compile(document["constraint"]))
        cases = [
            ("suspend", ["chat", "map"], ["chat"], ["chat"], True),
            ("ancestor bound violated", ["chat", "map"], ["chat"], ["chat", "map"], False),
            ("configuration erased", ["chat"], ["chat"], ["chat"], False),
            ("restore", ["chat", "map"], ["chat", "map"], ["chat", "map"], True),
            ("restoration missing", ["chat", "map"], ["chat", "map"], ["chat"], False),
            ("all suspended", ["chat", "map"], [], [], True),
            ("extra capability", ["chat", "map"], ["chat", "map", "video"], ["chat", "map", "video"], False),
        ]
        for name, local, parent, effective, expected in cases:
            with self.subTest(name=name):
                state = dict(local_before=["chat", "map"], local=local,
                             parent_effective=parent, effective=effective)
                self.assertEqual(bool(program.evaluate({"state": json_to_cel(state)})), expected)

    def test_original_requirement_excerpts(self):
        excerpts = dict(re.findall(
            r"\*\*UID\*\*: ([\w-]+)\n\n([^\n]+)",
            (HERE / "requirements.md").read_text(),
        ))
        self.assertEqual(set(excerpts), UIDS)
        for uid, relative in [
            ("RF-014", "requirements/functional.md"),
            ("RN-009", "requirements/business-rules.md"),
            ("RN-012", "requirements/business-rules.md"),
        ]:
            source = (ROOT / relative).read_text()
            self.assertIn(f"| {uid} | Accepted | {excerpts[uid]} |", source)
        decision = (ROOT / "decisions/003-capability-composition.md").read_text()
        self.assertIn("Status: Accepted", decision)
        self.assertIn(f"## Decision\n{excerpts['DD-003']}\n", decision)

    def test_traceability_ranges(self):
        for filename in ("capabilities.feature", "capabilities.yaml"):
            with self.subTest(file=filename):
                markers = re.findall(
                    r"@relation\(([\w-]+), scope=(range_start|range_end)\)",
                    (HERE / filename).read_text(),
                )
                self.assertEqual(len(markers), 8)
                self.assertEqual({uid for uid, kind in markers if kind == "range_start"}, UIDS)
                stack = []
                for uid, kind in markers:
                    if kind == "range_start":
                        stack.append(uid)
                    else:
                        self.assertTrue(stack)
                        self.assertEqual(stack.pop(), uid)
                self.assertEqual(stack, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
