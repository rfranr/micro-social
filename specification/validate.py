"""Validate the bounded specification and actual capability implementation results."""
import json
from pathlib import Path
import re
import subprocess
import unittest

from celpy import Environment, json_to_cel
from gherkin.parser import Parser
import yaml

HERE = Path(__file__).resolve().parent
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

    def test_implementation_results_against_cel(self):
        # @relation(RF-014)
        # @relation(RN-009)
        # @relation(RN-012)
        # @relation(DD-003)
        # Reuse the unchanged CEL source as an independent postcondition oracle.
        document = yaml.safe_load((HERE / "capabilities.yaml").read_text())
        env = Environment()
        program = env.program(env.compile(document["constraint"]))
        result = subprocess.run(
            ["node", "--input-type=module", "--eval", r"""
import { inspectCapabilityComposition as inspect,
         changeLocalCapabilitySelection as change } from './domain/capabilities.ts';
const both = ['chat', 'map'];
const selections = [[], ['chat'], ['map'], both];
const states = [];
let transitions = 0;
for (const community of selections) for (const event of selections)
  for (const space of selections) {
    const before = new Map([
      ['platform', { parent: null, configured: new Set(both) }],
      ['community', { parent: 'platform', configured: new Set(community) }],
      ['event', { parent: 'community', configured: new Set(event) }],
      ['space', { parent: 'event', configured: new Set(space) }],
    ]);
    for (const target of ['community', 'event']) for (const requested of selections) {
      const current = before.get(target);
      const available = inspect(before, current.parent).effective;
      // OQ-005 remains open: test only edits satisfying the existing precondition.
      if (requested.some(c => !current.configured.has(c) && !available.has(c))) continue;
      const after = change(before, target, new Set(requested));
      transitions++;
      const descendants = target === 'community' ? ['event', 'space'] : ['space'];
      for (const node of descendants) {
        const actual = inspect(after, node);
        states.push({
          local_before: [...before.get(node).configured],
          local: [...after.get(node).configured],
          parent_effective: [...inspect(after, after.get(node).parent).effective],
          effective: [...actual.effective],
        });
      }
    }
  }
console.log(JSON.stringify({ transitions, states }));
"""], cwd=HERE.parent, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        actual = json.loads(result.stdout)
        self.assertEqual(actual["transitions"], 452)
        self.assertEqual(len(actual["states"]), 708)
        for number, state in enumerate(actual["states"]):
            with self.subTest(case=number, state=state):
                self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))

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
