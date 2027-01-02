"""Verification tests."""
from .common import *


class CommunitySpecificationTests(unittest.TestCase):
    def test_rejection_predicate(self):
        program = self.programs()["reject"]
        before = [{"id": "", "theme": ""}, {"id": "other", "theme": "retained"}]
        for operation, identity in [("create", ""), ("inspect", "missing")]:
            state = dict(operation=operation, id=identity, before=before, after=before, error="Error")
            self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))
            for change in [{"after": []}, {"error": "none"},
                           {"id": "missing" if operation == "create" else ""}]:
                self.assertFalse(bool(program.evaluate({"state": json_to_cel({**state, **change})})))

    # @relation(RF-001)
    # @relation(RF-003)
    # @relation(DD-001)
    def programs(self):
        document = yaml.safe_load((HERE / "communities.yaml").read_text())
        self.assertEqual(set(document), {"constraints"})
        self.assertEqual(set(document["constraints"]), {"create", "inspect", "reject"})
        return {name: compile_cel(source)
                for name, source in document["constraints"].items()}

    def test_gherkin_syntax_and_acceptance_names(self):
        scenarios = validate_scenarios(HERE / "communities.feature", ROOT / "implementation/domain" / "communities.test.ts", minimum_steps=5)
        self.assertEqual(len(scenarios), 4)

    def test_cel_positive_and_negative_postconditions(self):
        programs = self.programs()
        indie = {"id": "indie", "theme": "indie music"}
        cinema = {"id": "cinema", "theme": "film discussion"}
        jazz = {"id": "jazz", "theme": "jazz"}
        changed = {**indie, "theme": "changed"}
        create = dict(before=[indie], after=[indie, cinema], requested=cinema)
        inspect = dict(before=[indie, cinema], after=[indie, cinema],
                       id="indie", observed={"theme": "indie music"})
        cases = [
            ("create", "fresh addition", create, True),
            ("create", "empty snapshot", {**create, "before": [], "after": [cinema]}, True),
            ("create", "unordered entries", {**create, "after": [cinema, indie]}, True),
            ("create", "missing addition", {**create, "after": [indie]}, False),
            ("create", "wrong theme", {**create, "after": [indie, {**cinema, "theme": "wrong"}]}, False),
            ("create", "existing theme changed", {**create, "after": [changed, cinema]}, False),
            ("create", "existing community erased", {**create, "after": [cinema, jazz]}, False),
            ("create", "extra addition", {**create, "after": [indie, cinema, jazz]}, False),
            ("create", "identity reused", {**create, "requested": indie}, False),
            ("create", "duplicate after identity", {**create, "after": [cinema, cinema]}, False),
            ("inspect", "matching observation", inspect, True),
            ("inspect", "unordered entries", {**inspect, "after": [cinema, indie]}, True),
            ("inspect", "wrong observation", {**inspect, "observed": {"theme": "wrong"}}, False),
            ("inspect", "missing identity", {**inspect, "id": "missing"}, False),
            ("inspect", "snapshot mutated", {**inspect, "after": [changed, cinema]}, False),
            ("inspect", "extra community", {**inspect, "after": [indie, cinema, jazz]}, False),
            ("inspect", "community erased", {**inspect, "after": [indie]}, False),
            ("inspect", "duplicate replaces another", {**inspect, "after": [indie, indie]}, False),
        ]
        for operation, name, state, expected in cases:
            with self.subTest(operation=operation, case=name):
                self.assertEqual(bool(programs[operation].evaluate({"state": json_to_cel(state)})),
                                 expected)

    def test_implementation_results_against_cel(self):
        programs = self.programs()
        actual = run_node(r"""
import { createCommunity as create, inspectCommunity as inspect } from './implementation/domain/communities.ts';
const themes = ['indie music', 'film discussion', 'jazz'];
const entries = snapshot => [...snapshot].map(([id, community]) => ({ id, theme: community.theme }));
const creations = [];
const inspections = [];
for (let size = 0; size <= 4; size++) for (const existingTheme of themes)
  for (const theme of themes) {
    const before = new Map(Array.from({ length: size }, (_, i) =>
      [`existing-${i}`, { theme: existingTheme }]));
    // Capture before the call, never reconstruct the expected state from its result.
    const original = entries(before);
    const requested = { id: 'new-community', theme };
    const after = create(before, requested.id, requested.theme);
    creations.push({ before: original, after: entries(after), requested });
    if (JSON.stringify(entries(before)) !== JSON.stringify(original))
      throw new Error('creation mutated its input');
    // Test-only external event context; no production event lifecycle is implied.
    const context = new Set(['event-a', 'event-b']);
    for (let phase = 0; phase < 2; phase++) {
      if (phase === 1) context.clear();
      for (const id of after.keys()) {
        const prior = entries(after);
        const observed = inspect(after, id);
        inspections.push({ before: prior, after: entries(after), id, observed });
      }
    }
  }
console.log(JSON.stringify({ creations, inspections }));
""")
        self.assertEqual(len(actual["creations"]), 45)
        self.assertEqual(len(actual["inspections"]), 270)
        for operation, states in (("create", actual["creations"]),
                                  ("inspect", actual["inspections"])):
            for number, state in enumerate(states):
                with self.subTest(operation=operation, case=number):
                    self.assertTrue(bool(programs[operation].evaluate({"state": json_to_cel(state)})))
