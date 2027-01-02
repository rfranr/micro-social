"""Verification tests."""
from .common import *


class SpecificationTests(unittest.TestCase):
    def test_rejection_predicate(self):
        document = yaml.safe_load((HERE / "capabilities.yaml").read_text())
        program = compile_cel(document["reject"])
        for operation in ["inspect", "change"]:
            before = [dict(id="", parent=None, configured=[])]
            state = dict(operation=operation, error="Error", target="missing", before=before, after=before)
            self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))
            for change in [{"after": []}, {"error": "none"}, {"target": ""}]:
                self.assertFalse(bool(program.evaluate({"state": json_to_cel({**state, **change})})))

    def test_gherkin_syntax(self):
        scenarios = validate_scenarios(HERE / "capabilities.feature", ROOT / "implementation/domain" / "capabilities.test.ts", minimum_steps=5)
        self.assertEqual(len(scenarios), 3)

    def test_yaml_and_cel_postconditions(self):
        document = yaml.safe_load((HERE / "capabilities.yaml").read_text())
        self.assertEqual(set(document), {"constraint", "reject"})
        program = compile_cel(document["constraint"])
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
        program = compile_cel(document["constraint"])
        actual = run_node(r"""
import { inspectCapabilityComposition as inspect,
         changeLocalCapabilitySelection as change } from './implementation/domain/capabilities.ts';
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
""")
        self.assertEqual(actual["transitions"], 452)
        self.assertEqual(len(actual["states"]), 708)
        for number, state in enumerate(actual["states"]):
            with self.subTest(case=number, state=state):
                self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))

    def test_traceability_ranges(self):
        artifacts = {
            "capabilities.feature": UIDS,
            "capabilities.yaml": UIDS,
            "communities.feature": {"RF-001", "RF-003", "DD-001"},
            "communities.yaml": {"RF-001", "RF-003", "DD-001"},
            "../../implementation/domain/communities.ts": {"RF-001", "RF-003", "DD-001"},
            "../../implementation/domain/communities.test.ts": {"RF-001", "RF-003", "DD-001"},
            **{filename: {"RF-004"} for filename in
               ("events.feature", "events.yaml", "../../implementation/domain/events.test.ts")},
            "../../implementation/domain/events.ts": {"RF-004", "RF-010"},
            **{filename: {"RF-018", "RN-026", "DD-007"}
               for filename in ("restricted-access.feature", "restricted-access.yaml",
                                "../../implementation/domain/restricted-access.ts", "../../implementation/domain/restricted-access.test.ts")},
            **{filename: {"RF-015", "RN-013", "RN-014", "RN-015", "RN-024", "DD-004"}
               for filename in ("ownership.feature", "ownership.yaml",
                                "../../implementation/domain/ownership.ts", "../../implementation/domain/ownership.test.ts")},
            **{filename: {"RF-005", "RF-017", "RN-020", "RN-021", "RN-022", "DD-006"}
               for filename in ("event-interest.feature", "event-interest.yaml",
                                "../../implementation/domain/event-interest.ts", "../../implementation/domain/event-interest.test.ts")},
            **{filename: {"RF-011", "RN-006", "RF-012", "RF-013", "RN-004", "RN-005", "RN-007", "DD-002"}
               for filename in ("social-spaces.feature", "social-spaces.yaml",
                                "../../implementation/domain/social-spaces.ts", "../../implementation/domain/social-spaces.test.ts")},

            **{filename: {"RF-010"} for filename in
               ("scheduling.feature", "scheduling.yaml", "../../implementation/domain/scheduling.test.ts")},
            **{filename: {"RF-007", "RN-023"} for filename in
               ("event-removal.feature", "event-removal.yaml", "../../implementation/domain/event-removal.ts",
                "../../implementation/domain/event-removal.test.ts", "../../verification/conformance/event-removal.cases.ts",
                "../../verification/conformance/event-removal.test.ts",
                "../../verification/validation/test_event_removal.py")},
            "../../verification/validation/test_ephemeral_context_removal.py": {"RF-008", "RF-016", "DD-002"},
            **{filename: {"RF-008", "RF-016", "DD-002", "DD-005"} for filename in
               ("ephemeral-context-removal.feature", "ephemeral-context-removal.yaml",
                "../../implementation/domain/ephemeral-context-removal.ts", "../../implementation/domain/ephemeral-context-removal.test.ts",
                "../../verification/conformance/ephemeral-context-removal.cases.ts",
                "../../verification/conformance/ephemeral-context-removal.test.ts")},




            **{filename: {"RF-002", "RN-003", "RN-016", "RN-022", "DD-006"}
               for filename in ("subscriptions.feature", "subscriptions.yaml",
                                "../../implementation/domain/subscriptions.ts", "../../implementation/domain/subscriptions.test.ts")},
        }
        for filename, uids in artifacts.items():
            with self.subTest(file=filename):
                markers = re.findall(
                    r"@relation\(([\w-]+), scope=(range_start|range_end)\)",
                    (HERE / filename).read_text(),
                )
                self.assertEqual(len(markers), 2 * len(uids))
                self.assertEqual({uid for uid, kind in markers if kind == "range_start"}, uids)
                stack = []
                for uid, kind in markers:
                    if kind == "range_start":
                        stack.append(uid)
                    else:
                        self.assertTrue(stack)
                        self.assertEqual(stack.pop(), uid)
                self.assertEqual(stack, [])
