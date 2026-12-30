"""Validate bounded specifications and actual TypeScript implementation results."""
import json
from pathlib import Path
import re
import subprocess
import unittest

from celpy import Environment, json_to_cel
from gherkin.parser import Parser
import yaml

HERE = Path(__file__).resolve().parent
UIDS = {"RF-014", "RN-009", "RN-010", "RN-011", "RN-012", "DD-003"}


def compile_cel(source):
    env = Environment()
    return env.program(env.compile(source))


def run_node(source, cwd=HERE.parent):
    result = subprocess.run(
        ["node", "--input-type=module", "--eval", source], cwd=cwd,
        capture_output=True, text=True, timeout=30,
    )
    if result.returncode != 0:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def validate_scenarios(feature_path, test_path, minimum_steps=None):
    feature = Parser().parse(feature_path.read_text())
    scenarios = [child["scenario"] for child in feature["feature"]["children"]]
    tests = test_path.read_text()
    for scenario in scenarios:
        if minimum_steps is not None:
            if minimum_steps == 0:
                continue
            if minimum_steps < 0:
                raise ValueError("minimum_steps must be non-negative")
        if minimum_steps is not None and len(scenario["steps"]) < minimum_steps:
            raise AssertionError(f"Scenario has too few steps: {scenario['name']}")
        if f"test('{scenario['name']}'" not in tests:
            raise AssertionError(f"Missing acceptance test: {scenario['name']}")
    return scenarios


class SpecificationTests(unittest.TestCase):
    def test_rejection_predicate(self):
        document = yaml.safe_load((HERE / "capabilities.yaml").read_text())
        env = Environment()
        program = compile_cel(document["reject"])
        for operation in ["inspect", "change"]:
            before = [dict(id="", parent=None, configured=[])]
            state = dict(operation=operation, error="Error", target="missing", before=before, after=before)
            self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))
            for change in [{"after": []}, {"error": "none"}, {"target": ""}]:
                self.assertFalse(bool(program.evaluate({"state": json_to_cel({**state, **change})})))

    def test_gherkin_syntax(self):
        feature = Parser().parse((HERE / "capabilities.feature").read_text())
        scenarios = [child["scenario"] for child in feature["feature"]["children"]]
        self.assertEqual(len(scenarios), 3)
        self.assertTrue(all(len(scenario["steps"]) >= 5 for scenario in scenarios))
        tests = (HERE.parent / "domain" / "capabilities.test.ts").read_text()
        for scenario in scenarios:
            self.assertIn(f"test('{scenario['name']}'", tests)

    def test_yaml_and_cel_postconditions(self):
        document = yaml.safe_load((HERE / "capabilities.yaml").read_text())
        self.assertEqual(set(document), {"constraint", "reject"})
        env = Environment()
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
        env = Environment()
        program = compile_cel(document["constraint"])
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
        artifacts = {
            "capabilities.feature": UIDS,
            "capabilities.yaml": UIDS,
            "communities.feature": {"RF-001", "RF-003", "DD-001"},
            "communities.yaml": {"RF-001", "RF-003", "DD-001"},
            "../domain/communities.ts": {"RF-001", "RF-003", "DD-001"},
            "../domain/communities.test.ts": {"RF-001", "RF-003", "DD-001"},
            **{filename: {"RF-004"} for filename in
               ("events.feature", "events.yaml", "../domain/events.test.ts")},
            "../domain/events.ts": {"RF-004", "RF-010"},
            **{filename: {"RF-018", "RN-026", "DD-007"}
               for filename in ("restricted-access.feature", "restricted-access.yaml",
                                "../domain/restricted-access.ts", "../domain/restricted-access.test.ts")},
            **{filename: {"RF-015", "RN-013", "RN-014", "RN-015", "RN-024", "DD-004"}
               for filename in ("ownership.feature", "ownership.yaml",
                                "../domain/ownership.ts", "../domain/ownership.test.ts")},
            **{filename: {"RF-005", "RF-017", "RN-020", "RN-021", "RN-022", "DD-006"}
               for filename in ("event-interest.feature", "event-interest.yaml",
                                "../domain/event-interest.ts", "../domain/event-interest.test.ts")},
            **{filename: {"RF-011", "RN-006", "RF-012", "RF-013", "RN-004", "RN-005", "RN-007", "DD-002"}
               for filename in ("social-spaces.feature", "social-spaces.yaml",
                                "../domain/social-spaces.ts", "../domain/social-spaces.test.ts")},

            **{filename: {"RF-010"} for filename in
               ("scheduling.feature", "scheduling.yaml", "../domain/scheduling.test.ts")},
            **{filename: {"RF-002", "RN-003", "RN-016", "RN-022", "DD-006"}
               for filename in ("subscriptions.feature", "subscriptions.yaml",
                                "../domain/subscriptions.ts", "../domain/subscriptions.test.ts")},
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
        env = Environment()
        return {name: compile_cel(source)
                for name, source in document["constraints"].items()}

    def test_gherkin_syntax_and_acceptance_names(self):
        feature = Parser().parse((HERE / "communities.feature").read_text())
        scenarios = [child["scenario"] for child in feature["feature"]["children"]]
        tests = (HERE.parent / "domain" / "communities.test.ts").read_text()
        self.assertEqual(len(scenarios), 4)
        for scenario in scenarios:
            self.assertGreaterEqual(len(scenario["steps"]), 5)
            self.assertIn(f"test('{scenario['name']}'", tests)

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
        result = subprocess.run(
            ["node", "--input-type=module", "--eval", r"""
import { createCommunity as create, inspectCommunity as inspect } from './domain/communities.ts';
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
"""], cwd=HERE.parent, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        actual = json.loads(result.stdout)
        self.assertEqual(len(actual["creations"]), 45)
        self.assertEqual(len(actual["inspections"]), 270)
        for operation, states in (("create", actual["creations"]),
                                  ("inspect", actual["inspections"])):
            for number, state in enumerate(states):
                with self.subTest(operation=operation, case=number):
                    self.assertTrue(bool(programs[operation].evaluate({"state": json_to_cel(state)})))


class SubscriptionSpecificationTests(unittest.TestCase):
    def test_rejection_predicate(self):
        program = self.programs()["reject"]
        for operation in ["subscribe", "inspect"]:
            state = dict(operation=operation, error="Error", requested=dict(userId="", communityId="missing"),
                         before=[dict(userId="alice", communityId="")],
                         after=[dict(userId="alice", communityId="")],
                         communities_before=[dict(id="", theme="")], communities_after=[dict(id="", theme="")])
            self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))
            for change in [{"after": []}, {"communities_after": []}, {"error": "none"},
                           {"requested": dict(userId="", communityId="")}]:
                self.assertFalse(bool(program.evaluate({"state": json_to_cel({**state, **change})})))

    # @relation(RF-002)
    # @relation(RN-003)
    # @relation(RN-016)
    # @relation(RN-022)
    # @relation(DD-006)
    def programs(self):
        document = yaml.safe_load((HERE / "subscriptions.yaml").read_text())
        self.assertEqual(set(document), {"constraints"})
        self.assertEqual(set(document["constraints"]), {"subscribe", "inspect", "reject"})
        env = Environment()
        return {name: compile_cel(source)
                for name, source in document["constraints"].items()}

    def test_gherkin_syntax_and_acceptance_names(self):
        feature = Parser().parse((HERE / "subscriptions.feature").read_text())
        scenarios = [child["scenario"] for child in feature["feature"]["children"]]
        tests = (HERE.parent / "domain" / "subscriptions.test.ts").read_text()
        self.assertEqual(len(scenarios), 4)
        for scenario in scenarios:
            self.assertGreaterEqual(len(scenario["steps"]), 5)
            self.assertIn(f"test('{scenario['name']}'", tests)

    def test_cel_positive_and_negative_postconditions(self):
        programs = self.programs()
        communities = [{"id": "indie", "theme": "music"}, {"id": "cinema", "theme": "film"}]
        requested = {"userId": "alice", "communityId": "indie"}
        other = {"userId": "bob", "communityId": "cinema"}
        extra = {"userId": "alice", "communityId": "cinema"}
        base = dict(communities_before=communities, communities_after=communities,
                    before=[other], after=[other, requested], requested=requested)
        repeat = {**base, "before": [other, requested]}
        observation = {**repeat, "observed": True}
        absent = {**base, "after": [other], "observed": False}
        cases = [
            ("subscribe", "first subscription", base, True),
            ("subscribe", "empty relation set", {**base, "before": [], "after": [requested]}, True),
            ("subscribe", "idempotent repeat", repeat, True),
            ("subscribe", "unordered pairs and communities", {**repeat, "after": [requested, other], "communities_after": communities[::-1]}, True),
            ("subscribe", "missing addition", {**base, "after": [other]}, False),
            ("subscribe", "duplicate requested pair", {**repeat, "after": [other, requested, requested]}, False),
            ("subscribe", "duplicate replaces another", {**base, "after": [requested, requested]}, False),
            ("subscribe", "other pair removed", {**base, "after": [requested]}, False),
            ("subscribe", "extra unrelated pair", {**base, "after": [other, requested, extra]}, False),
            ("subscribe", "wrong user", {**base, "after": [other, {**requested, "userId": "wrong"}]}, False),
            ("subscribe", "wrong community", {**base, "after": [other, extra]}, False),
            ("subscribe", "repeat loses pair", {**repeat, "after": [other]}, False),
            ("subscribe", "community changed", {**base, "communities_after": [{"id": "indie", "theme": "changed"}, communities[1]]}, False),
            ("subscribe", "community removed", {**base, "communities_after": communities[:1]}, False),
            ("subscribe", "community added", {**base, "communities_after": communities + [{"id": "extra", "theme": "extra"}]}, False),
            ("subscribe", "nonexistent target", {**base, "requested": {**requested, "communityId": "missing"}}, False),
            ("inspect", "present", observation, True),
            ("inspect", "absent", absent, True),
            ("inspect", "empty relation set", {**absent, "before": [], "after": []}, True),
            ("inspect", "unordered", {**observation, "after": [requested, other]}, True),
            ("inspect", "false negative", {**observation, "observed": False}, False),
            ("inspect", "false positive", {**absent, "observed": True}, False),
            ("inspect", "pair added", {**absent, "after": [other, requested]}, False),
            ("inspect", "pair removed", {**observation, "after": [other]}, False),
            ("inspect", "duplicate pair", {**observation, "after": [requested, requested]}, False),
            ("inspect", "community changed", {**observation, "communities_after": communities[:1]}, False),
        ]
        self.assertEqual(len(cases), 26)
        for operation, name, state, expected in cases:
            with self.subTest(operation=operation, case=name):
                self.assertEqual(bool(programs[operation].evaluate({"state": json_to_cel(state)})), expected)

    def test_implementation_results_against_cel(self):
        programs = self.programs()
        result = subprocess.run(
            ["node", "--input-type=module", "--eval", r"""
import { createCommunity } from './domain/communities.ts';
import { subscribeToCommunity as subscribe, inspectSubscription as inspect } from './domain/subscriptions.ts';
const communities = createCommunity(createCommunity(new Map(), 'indie', 'music'), 'cinema', 'music');
const pairs = ['alice', 'bob'].flatMap(userId => ['indie', 'cinema'].map(communityId => ({userId, communityId})));
const capture = snapshot => ({
  communities: [...snapshot.communities].map(([id, c]) => ({id, theme: c.theme})),
  subscriptions: snapshot.subscriptions.map(p => ({...p})),
});
const state = (prior, after, requested) => ({
  communities_before: prior.communities, communities_after: capture(after).communities,
  before: prior.subscriptions, after: capture(after).subscriptions, requested,
});
const subscriptions = [], inspections = [];
for (let mask = 0; mask < 16; mask++) for (const requested of pairs) {
  let snapshot = {communities, subscriptions: pairs.filter((_, bit) => mask & (1 << bit))};
  for (let phase = 0; phase < 2; phase++) {
    const prior = capture(snapshot);
    const after = subscribe(snapshot, requested.userId, requested.communityId);
    subscriptions.push(state(prior, after, requested));
    if (JSON.stringify(capture(snapshot)) !== JSON.stringify(prior))
      throw new Error('subscribe mutated input');
    for (const pair of pairs) {
      const saved = capture(after);
      const observed = inspect(after, pair.userId, pair.communityId);
      inspections.push({...state(saved, after, pair), observed});
    }
    snapshot = after;
  }
}
console.log(JSON.stringify({subscriptions, inspections}));
"""], cwd=HERE.parent, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        actual = json.loads(result.stdout)
        self.assertEqual(len(actual["subscriptions"]), 128)
        self.assertEqual(len(actual["inspections"]), 512)
        for operation, states in (("subscribe", actual["subscriptions"]),
                                  ("inspect", actual["inspections"])):
            for number, state in enumerate(states):
                with self.subTest(operation=operation, case=number):
                    self.assertTrue(bool(programs[operation].evaluate({"state": json_to_cel(state)})))


class EventSpecificationTests(unittest.TestCase):
    def test_rejection_predicate(self):
        document = yaml.safe_load((HERE / "events.yaml").read_text())
        env = Environment()
        program = compile_cel(document["constraints"]["reject"])
        for identity, community in [("", "c"), ("fresh", "missing"), ("", "missing")]:
            state = dict(error="Error", requested=dict(id=identity, communityId=community),
                         before=[dict(id="", description="retained")], after=[dict(id="", description="retained")],
                         communities_before=[dict(id="c", theme="")], communities_after=[dict(id="c", theme="")])
            self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))
            for change in [{"after": []}, {"communities_after": []}, {"error": "none"},
                           {"requested": dict(id="fresh", communityId="c")}]:
                self.assertFalse(bool(program.evaluate({"state": json_to_cel({**state, **change})})))

    # @relation(RF-004)
    def program(self):
        document = yaml.safe_load((HERE / "events.yaml").read_text())
        self.assertEqual(set(document), {"constraints"})
        self.assertEqual(set(document["constraints"]), {"incorporate", "reject"})
        env = Environment()
        return compile_cel(document["constraints"]["incorporate"])

    def test_gherkin_syntax_and_acceptance_names(self):
        feature = Parser().parse((HERE / "events.feature").read_text())
        scenarios = [child["scenario"] for child in feature["feature"]["children"]]
        tests = (HERE.parent / "domain" / "events.test.ts").read_text()
        self.assertEqual(len(scenarios), 4)
        for scenario in scenarios:
            self.assertGreaterEqual(len(scenario["steps"]), 5)
            self.assertIn(f"test('{scenario['name']}'", tests)

    def test_cel_positive_and_negative_postconditions(self):
        program = self.program()
        communities = [{"id": "indie", "theme": "music"}, {"id": "cinema", "theme": "music"}]
        existing = dict(id="existing", communityId="indie", description="concert",
                        provenance=dict(actorId="alice", kind="user"))
        requested = dict(id="fresh", communityId="cinema", description="screening",
                         provenance=dict(actorId="collector", kind="automated-agent"))
        base = dict(communities_before=communities, communities_after=communities,
                    before=[existing], after=[existing, requested], requested=requested)
        cases = [
            ("agent addition", base, True),
            ("empty events", {**base, "before": [], "after": [requested]}, True),
            ("unordered", {**base, "after": [requested, existing], "communities_after": communities[::-1]}, True),
            ("user addition", {**base, "requested": existing, "before": [], "after": [existing]}, True),
            ("missing addition", {**base, "after": [existing]}, False),
            ("existing erased", {**base, "after": [requested, {**existing, "id": "other"}]}, False),
            ("extra addition", {**base, "after": [existing, requested, {**existing, "id": "extra"}]}, False),
            ("duplicate identity", {**base, "after": [requested, requested]}, False),
            ("nonfresh request", {**base, "requested": existing}, False),
            ("missing community", {**base, "requested": {**requested, "communityId": "missing"}}, False),
            ("invalid kind", {**base, "requested": {**requested, "provenance": {"actorId": "collector", "kind": "other"}}}, False),
            ("community changed", {**base, "communities_after": [{"id": "indie", "theme": "changed"}, communities[1]]}, False),
            ("community erased", {**base, "communities_after": communities[:1]}, False),
            ("community added", {**base, "communities_after": communities + [{"id": "extra", "theme": "music"}]}, False),
            ("duplicate community replaces another", {**base, "communities_after": [communities[0], communities[0]]}, False),
        ]
        # Distinguish each requested/preserved data field, including provenance components.
        for field, value in (("id", "wrong"), ("communityId", "indie"), ("description", "wrong"),
                             ("provenance", {"actorId": "wrong", "kind": "automated-agent"}),
                             ("provenance", {"actorId": "collector", "kind": "user"})):
            cases.append((f"requested {field} changed to {value}",
                          {**base, "after": [existing, {**requested, field: value}]}, False))
        for field, value in (("communityId", "cinema"), ("description", "wrong"),
                             ("provenance", {"actorId": "wrong", "kind": "user"}),
                             ("provenance", {"actorId": "alice", "kind": "automated-agent"})):
            cases.append((f"existing {field} changed to {value}",
                          {**base, "after": [{**existing, field: value}, requested]}, False))
        self.assertEqual(len(cases), 24)
        for name, state, expected in cases:
            with self.subTest(case=name):
                self.assertEqual(bool(program.evaluate({"state": json_to_cel(state)})), expected)

    def test_implementation_results_against_cel(self):
        program = self.program()
        result = subprocess.run(
            ["node", "--input-type=module", "--eval", r"""
import { createCommunity } from './domain/communities.ts';
import { incorporateEvent } from './domain/events.ts';
const communities = createCommunity(createCommunity(new Map(), 'indie', 'music'), 'cinema', 'music');
// Copy all modeled data before invocation; never derive before-state from after-state.
const capture = snapshot => ({
  communities: [...snapshot.communities].map(([id, c]) => ({id, theme: c.theme})),
  events: [...snapshot.events].map(([id, e]) => ({id, communityId: e.communityId,
    ...structuredClone(e)})),
});
const kinds = ['user', 'automated-agent'];
const states = [];
for (let size = 0; size <= 4; size++) for (const communityId of ['indie', 'cinema'])
  for (const kind of kinds) for (const description of ['', 'existing', 'concert'])
    for (const actorId of ['actor', 'a:b']) {
      const before = {communities, events: new Map(Array.from({length: size}, (_, i) =>
        [`existing-${i}`, {communityId: i % 2 ? 'cinema' : 'indie', description: 'existing',
          provenance: {actorId: `actor-${i}`, kind: kinds[i % 2]}}]))};
      const prior = capture(before);
      const requested = {id: 'fresh', communityId, description, provenance: {actorId, kind}};
      const after = incorporateEvent(before, requested.id, communityId, description, {...requested.provenance});
      const actual = capture(after);
      if (JSON.stringify(capture(before)) !== JSON.stringify(prior))
        throw new Error('incorporation mutated input');
      states.push({communities_before: prior.communities, communities_after: actual.communities,
        before: prior.events, after: actual.events, requested});
    }
console.log(JSON.stringify(states));
"""], cwd=HERE.parent, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        states = json.loads(result.stdout)
        self.assertEqual(len(states), 120)
        for number, state in enumerate(states):
            with self.subTest(case=number):
                self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))


class SchedulingSpecificationTests(unittest.TestCase):
    # @relation(RF-010)
    def program(self):
        document = yaml.safe_load((HERE / "scheduling.yaml").read_text())
        self.assertEqual(set(document), {"constraints"})
        self.assertEqual(set(document["constraints"]), {"schedule", "reject"})
        env = Environment()
        return compile_cel(document["constraints"]["schedule"])

    def test_gherkin_syntax_and_acceptance_names(self):
        feature = Parser().parse((HERE / "scheduling.feature").read_text())
        scenarios = [child["scenario"] for child in feature["feature"]["children"]]
        tests = (HERE.parent / "domain" / "scheduling.test.ts").read_text()
        self.assertEqual(len(scenarios), 4)
        for scenario in scenarios:
            self.assertGreaterEqual(len(scenario["steps"]), 5)
            self.assertIn(f"test('{scenario['name']}'", tests)

    def test_actual_rejections_against_cel(self):
        expression = yaml.safe_load((HERE / "scheduling.yaml").read_text())["constraints"]["reject"]
        env = Environment()
        program = compile_cel(expression)
        result = subprocess.run(
            ["node", "--input-type=module", "--eval", r"""
import assert from 'node:assert/strict';
import { scheduleEvent } from './domain/events.ts';
const before = {communities: new Map([['c', {theme: 'opaque'}]]), events: new Map([
  ['target', {communityId: 'c', description: 'opaque', provenance: {actorId: 'a', kind: 'user'}}],
  ['scheduled', {communityId: 'c', description: 'prior', provenance: {actorId: 'b', kind: 'automated-agent'}, schedule: {start: -2, end: -1}}],
])};
const capture = s => ({events: [...s.events].map(([id,e]) => ({id,...structuredClone(e)})),
  communities: [...s.communities].map(([id,c]) => ({id,...structuredClone(c)}))});
const cases = [['missing',1001,1002,1000], ['scheduled',1001,1002,1000],
  ['target',1000,1002,1000], ['target',999,1002,1000],
  ['target',1001,1001,1000], ['target',1002,1001,1000]];
for (const value of [0.5, Number.MIN_SAFE_INTEGER - 1, Number.MAX_SAFE_INTEGER + 1])
  cases.push(['target',1001,1002,value], ['target',value,1002,1000], ['target',1001,value,1000]);
const states = [];
for (const [id,start,end,reference] of cases) {
  const prior = capture(before);
  const requested = {start,end};
  assert.throws(() => scheduleEvent(before,id,requested,reference),
    {name:'Error', message:'Invalid scheduling request'});
  const actual = capture(before);
  assert.deepEqual(actual,prior);
  assert.deepEqual(requested,{start,end});
  states.push({id,reference,requested,error:'Error',before:prior.events,after:actual.events,
    communities_before:prior.communities,communities_after:actual.communities});
}
console.log(JSON.stringify(states));
"""], cwd=HERE.parent, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        states = json.loads(result.stdout)
        self.assertEqual(len(states), 15)
        for state in states:
            self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))
            for change in [{"after": []}, {"communities_after": []}, {"error": "none"}]:
                self.assertFalse(bool(program.evaluate({"state": json_to_cel({**state, **change})})))

    def test_cel_positive_and_negative_postconditions(self):
        program = self.program()
        communities = [{"id": "indie", "theme": "music"}]
        target = dict(id="target", communityId="indie", description="opaque",
                      provenance=dict(actorId="original", kind="user"))
        other = dict(id="other", communityId="indie", description="film",
                     provenance=dict(actorId="collector", kind="automated-agent"),
                     schedule=dict(start=-2, end=-1))
        request = dict(start=1001, end=1002)
        scheduled = {**target, "schedule": request}
        base = dict(id="target", reference=1000, requested=request,
                    before=[target, other], after=[scheduled, other],
                    communities_before=communities, communities_after=communities)
        cases = [("valid", base, True),
                 ("unordered", {**base, "after": [other, scheduled]}, True)]
        # Alter the request AND result: temporal admissibility is independently checked.
        for name, reference, start, end, expected in [
            ("minimum", -9007199254740991, -9007199254740990, -9007199254740989, True),
            ("maximum", 9007199254740989, 9007199254740990, 9007199254740991, True),
            ("negative to zero", -2, -1, 0, True),
            ("start equals reference", 1000, 1000, 1002, False),
            ("past start", 1000, 999, 1002, False),
            ("zero interval", 1000, 1001, 1001, False),
            ("reversed interval", 1000, 1002, 1001, False),
            ("fractional reference", 1000.5, 1001, 1002, False),
            ("fractional start", 1000, 1001.5, 1002, False),
            ("fractional end", 1000, 1001, 1002.5, False),
            ("unsafe reference", -9007199254740992, 1001, 1002, False),
            ("unsafe start", 1000, 9007199254740992, 9007199254740993, False),
            ("unsafe end", 1000, 1001, 9007199254740992, False),
        ]:
            interval = dict(start=start, end=end)
            cases.append((name, {**base, "reference": reference, "requested": interval,
                                "after": [{**target, "schedule": interval}, other]}, expected))
        cases.extend([
            ("missing target", {**base, "id": "missing"}, False),
            ("already scheduled", {**base, "before": [scheduled, other]}, False),
            ("missing schedule", {**base, "after": [target, other]}, False),
            ("wrong schedule", {**base, "after": [{**target, "schedule": dict(start=1002, end=1003)}, other]}, False),
            ("event removed", {**base, "after": [scheduled]}, False),
            ("event added", {**base, "after": [scheduled, other, {**target, "id": "extra"}]}, False),
            ("duplicate identity", {**base, "after": [scheduled, scheduled]}, False),
            ("other schedule changed", {**base, "after": [scheduled, {**other, "schedule": request}]}, False),
            ("other data changed", {**base, "after": [scheduled, {**other, "description": "wrong"}]}, False),
            ("community changed", {**base, "communities_after": [{"id": "indie", "theme": "wrong"}]}, False),
            ("community removed", {**base, "communities_after": []}, False),
            ("community added", {**base, "communities_after": communities + [{"id": "extra", "theme": "film"}]}, False),
        ])
        for field, value in [("id", "wrong"), ("communityId", "wrong"), ("description", "wrong"),
                             ("provenance", dict(actorId="wrong", kind="user")),
                             ("provenance", dict(actorId="original", kind="automated-agent"))]:
            cases.append((f"target {field} changed to {value}",
                          {**base, "after": [{**scheduled, field: value}, other]}, False))
        self.assertEqual(len(cases), 32)
        for name, state, expected in cases:
            with self.subTest(case=name):
                self.assertEqual(bool(program.evaluate({"state": json_to_cel(state)})), expected)

    def test_implementation_results_against_cel(self):
        program = self.program()
        incorporation = EventSpecificationTests().program()
        result = subprocess.run(
            ["node", "--input-type=module", "--eval", r"""
import assert from 'node:assert/strict';
import { createCommunity } from './domain/communities.ts';
import { incorporateEvent, scheduleEvent } from './domain/events.ts';
const capture = snapshot => ({
  communities: [...snapshot.communities].map(([id, c]) => ({id, ...structuredClone(c)})),
  events: [...snapshot.events].map(([id, e]) => ({id, ...structuredClone(e)})),
});
const states = {schedule: [], incorporate: []};
function schedule(before, id, start, end, reference) {
  const prior = capture(before);
  const requested = {start, end};
  const argument = {...requested};
  const after = scheduleEvent(before, id, argument, reference);
  assert.deepEqual(capture(before), prior);
  argument.start = 42; argument.end = 43;
  const actual = capture(after);
  states.schedule.push({before: prior.events, after: actual.events,
    communities_before: prior.communities, communities_after: actual.communities,
    id, reference, requested});
  return after;
}
for (const kind of ['user', 'automated-agent'])
  for (const reference of [Number.MIN_SAFE_INTEGER, -2, 0, 1000, Number.MAX_SAFE_INTEGER - 2])
    for (const id of ['target', 'other']) {
      const communities = createCommunity(createCommunity(new Map(), 'indie', 'music'), 'cinema', 'film');
      let before = incorporateEvent({communities, events: new Map()}, 'target', 'indie', 'opaque',
        {actorId: 'original', kind});
      before = incorporateEvent(before, 'other', 'cinema', 'film', {actorId: 'collector', kind: 'automated-agent'});
      const first = schedule(before, id, reference + 1, reference + 2, reference);
      const both = schedule(first, id === 'target' ? 'other' : 'target',
        Number.MAX_SAFE_INTEGER - 1, Number.MAX_SAFE_INTEGER, Number.MAX_SAFE_INTEGER - 2);
      const prior = capture(both);
      const requested = {id: 'fresh', communityId: 'indie', description: 'new', provenance: {actorId: 'fresh-actor', kind}};
      const after = incorporateEvent(both, requested.id, requested.communityId, requested.description, {...requested.provenance});
      assert.deepEqual(capture(both), prior);
      const actual = capture(after);
      states.incorporate.push({before: prior.events, after: actual.events, requested,
        communities_before: prior.communities, communities_after: actual.communities});
    }
console.log(JSON.stringify(states));
"""], cwd=HERE.parent, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        states = json.loads(result.stdout)
        self.assertEqual(len(states["schedule"]), 40)
        self.assertEqual(len(states["incorporate"]), 20)
        for operation, oracle in [("schedule", program), ("incorporate", incorporation)]:
            for number, state in enumerate(states[operation]):
                with self.subTest(operation=operation, case=number):
                    self.assertTrue(bool(oracle.evaluate({"state": json_to_cel(state)})))


class SocialSpaceSpecificationTests(unittest.TestCase):
    def test_rejection_predicate(self):
        document = yaml.safe_load((HERE / "social-spaces.yaml").read_text())
        env = Environment()
        program = compile_cel(document["constraints"]["reject"])
        for identity, event in [("", "e"), ("fresh", "missing"), ("", "missing")]:
            state = dict(error="Error", requested=dict(id=identity, eventId=event),
                         before=[dict(id="", eventId="e")], after=[dict(id="", eventId="e")],
                         events_before=[dict(id="e")], events_after=[dict(id="e")],
                         communities_before=[dict(id="c", theme="")], communities_after=[dict(id="c", theme="")])
            self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))
            for change in [{"after": []}, {"events_after": []}, {"communities_after": []},
                           {"error": "none"}, {"requested": dict(id="fresh", eventId="e")}]:
                self.assertFalse(bool(program.evaluate({"state": json_to_cel({**state, **change})})))

    # @relation(RF-011)
    # @relation(RN-006)
    # @relation(RF-012)
    # @relation(RN-004)
    # @relation(RN-005)
    # @relation(RN-007)
    # @relation(DD-002)
    def program(self):
        document = yaml.safe_load((HERE / "social-spaces.yaml").read_text())
        self.assertEqual(set(document), {"constraints"})
        self.assertEqual(set(document["constraints"]), {"create", "reject", "open", "rejectOpen"})
        env = Environment()
        return compile_cel(document["constraints"]["create"])

    def test_gherkin_syntax_and_acceptance_names(self):
        feature = Parser().parse((HERE / "social-spaces.feature").read_text())
        scenarios = [child["scenario"] for child in feature["feature"]["children"]]
        tests = (HERE.parent / "domain" / "social-spaces.test.ts").read_text()
        self.assertEqual(len(scenarios), 9)
        for scenario in scenarios:
            self.assertGreaterEqual(len(scenario["steps"]), 5)
            self.assertIn(f"test('{scenario['name']}'", tests)

    def test_cel_positive_and_negative_postconditions(self):
        program = self.program()
        communities = [dict(id="indie", theme="music"), dict(id="cinema", theme="film")]
        events = [dict(id="concert", communityId="indie", description="opaque",
                       provenance=dict(actorId="event-agent", kind="automated-agent"),
                       schedule=dict(start=1, end=2)),
                  dict(id="screening", communityId="cinema", description="opaque",
                       provenance=dict(actorId="event-human", kind="user"))]
        existing = dict(id="existing", eventId="concert", provenance=dict(actorId="agent", kind="automated-agent"))
        requested = dict(id="fresh", eventId="concert", provenance=dict(actorId="alice", kind="user"))
        base = dict(before=[existing], after=[existing, requested], requested=requested,
                    events_before=events, events_after=events,
                    communities_before=communities, communities_after=communities)
        agent = {**requested, "provenance": dict(actorId="platform", kind="automated-agent")}
        cases = [
            ("human on event already having space", base, True),
            ("empty spaces", {**base, "before": [], "after": [requested]}, True),
            ("automatic", {**base, "requested": agent, "after": [existing, agent]}, True),
            ("unordered", {**base, "after": [requested, existing], "events_after": events[::-1],
                           "communities_after": communities[::-1]}, True),
            ("missing addition", {**base, "after": [existing]}, False),
            ("extra addition", {**base, "after": [existing, requested, {**existing, "id": "extra"}]}, False),
            ("prior space erased", {**base, "after": [requested, {**existing, "id": "other"}]}, False),
            ("duplicate identity", {**base, "after": [requested, requested]}, False),
            ("nonfresh request", {**base, "requested": existing}, False),
        ]
        # Alter request and result together to test admissibility independently.
        for name, value in [
            ("missing event", {**requested, "eventId": "missing"}),
            ("invalid kind", {**requested, "provenance": dict(actorId="alice", kind="organizer")}),
            ("non-string identity", {**requested, "provenance": dict(actorId=42, kind="user")}),
        ]:
            cases.append((name, {**base, "requested": value, "after": [existing, value]}, False))
        for field, value in [("id", "wrong"), ("eventId", "screening"),
                             ("provenance", dict(actorId="wrong", kind="user")),
                             ("provenance", dict(actorId="alice", kind="automated-agent"))]:
            cases.append((f"requested {field} {value}",
                          {**base, "after": [existing, {**requested, field: value}]}, False))
        for field, value in [("eventId", "screening"),
                             ("provenance", dict(actorId="wrong", kind="automated-agent")),
                             ("provenance", dict(actorId="agent", kind="user"))]:
            cases.append((f"prior space {field} {value}",
                          {**base, "after": [{**existing, field: value}, requested]}, False))
        for field, value in [("id", "wrong"), ("communityId", "cinema"), ("description", "wrong"),
                             ("provenance", dict(actorId="wrong", kind="automated-agent")),
                             ("provenance", dict(actorId="event-agent", kind="user")),
                             ("schedule", dict(start=2, end=3))]:
            cases.append((f"event {field} changed",
                          {**base, "events_after": [{**events[0], field: value}, events[1]]}, False))
        cases.extend([
            ("schedule lost", {**base, "events_after": [{k: v for k, v in events[0].items() if k != "schedule"}, events[1]]}, False),
            ("event removed", {**base, "events_after": events[:1]}, False),
            ("event added", {**base, "events_after": events + [{**events[0], "id": "extra"}]}, False),
            ("event duplicated", {**base, "events_after": [events[0], events[0]]}, False),
            ("community changed", {**base, "communities_after": [{**communities[0], "theme": "wrong"}, communities[1]]}, False),
            ("community removed", {**base, "communities_after": communities[:1]}, False),
            ("community added", {**base, "communities_after": communities + [dict(id="extra", theme="music")]}, False),
            ("community duplicated", {**base, "communities_after": [communities[0], communities[0]]}, False),
        ])
        self.assertEqual(len(cases), 33)
        for name, state, expected in cases:
            with self.subTest(case=name):
                self.assertEqual(bool(program.evaluate({"state": json_to_cel(state)})), expected)

    # @relation(RF-013)
    def test_opening_cel_boundaries_and_negative_postconditions(self):
        document = yaml.safe_load((HERE / "social-spaces.yaml").read_text())
        env = Environment()
        success = compile_cel(document["constraints"]["open"])
        rejection = compile_cel(document["constraints"]["rejectOpen"])
        base = dict(
            before=[dict(id="space", eventId="event", provenance=dict(actorId="alice", kind="user"))],
            events_before=[dict(id="event", schedule=dict(start=100, end=200))],
            communities_before=[dict(id="community", theme="music")], id="space", eventId="event")
        valid = {**base, "openedAt": 99,
                 "after":[dict(id="space", eventId="event", openedAt=99,
                               provenance=dict(actorId="alice", kind="user"))],
                 "events_after":base["events_before"], "communities_after":base["communities_before"]}
        self.assertTrue(bool(success.evaluate({"state": json_to_cel(valid)})))
        for changed in [
            {"openedAt": 100}, {"openedAt": 101}, {"openedAt": 1.5},
            {"openedAt": 9007199254740992},
            {"before":[dict(id="space", eventId="event", openedAt=1,
                             provenance=dict(actorId="alice", kind="user"))]},
            {"events_before":[dict(id="event")]}, {"after":[]},
            {"events_after":[]}, {"communities_after":[]},
            {"after":[dict(id="space", eventId="event", openedAt=99,
                            provenance=dict(actorId="wrong", kind="user"))]},
        ]:
            self.assertFalse(bool(success.evaluate({"state": json_to_cel({**valid, **changed})})))
        rejected_cases = [
            {"before":[], "id":"missing"},
            {"events_before":[dict(id="event")]},
            {"before":[dict(id="space", eventId="event", openedAt=1,
                             provenance=dict(actorId="alice", kind="user"))]},
            {"openedAt":100}, {"openedAt":1.5}, {"openedAt":9007199254740992},
        ]
        for changes in rejected_cases:
            state = {**base, "openedAt":99, "error":"Error",
                     "after":changes.get("before", base["before"]),
                     "events_after":changes.get("events_before", base["events_before"]),
                     "communities_after":base["communities_before"], **changes}
            with self.subTest(rejected=changes):
                self.assertTrue(bool(rejection.evaluate({"state": json_to_cel(state)})))
                self.assertFalse(bool(rejection.evaluate({"state": json_to_cel({**state,
                    "communities_after":[]})})))

    def test_implementation_results_against_cel(self):
        program = self.program()
        result = subprocess.run(
            ["node", "--input-type=module", "--eval", r"""
import assert from 'node:assert/strict';
import { createCommunity } from './domain/communities.ts';
import { incorporateEvent, scheduleEvent } from './domain/events.ts';
import { createSocialSpace } from './domain/social-spaces.ts';
const capture = snapshot => ({
  communities: [...snapshot.communities].map(([id, c]) => ({id, ...structuredClone(c)})),
  events: [...snapshot.events].map(([id, e]) => ({id, ...structuredClone(e)})),
  spaces: [...snapshot.spaces].map(([id, s]) => ({id, ...structuredClone(s)})),
});
const states = [];
const kinds = ['user', 'automated-agent'];
for (let size = 0; size <= 4; size++) for (const scheduled of [false, true])
  for (const eventId of ['concert', 'screening']) for (const kind of kinds)
    for (const actorId of ['creator', 'a:b']) for (const id of ['fresh', 'a:b']) {
      const communities = createCommunity(createCommunity(new Map(), 'indie', 'music'), 'cinema', 'film');
      let events = incorporateEvent({communities, events: new Map()}, 'concert', 'indie', 'opaque',
        {actorId: 'event-agent', kind: 'automated-agent'});
      events = incorporateEvent(events, 'screening', 'cinema', 'opaque', {actorId: 'event-human', kind: 'user'});
      if (scheduled) events = scheduleEvent(events, 'concert', {start: 1, end: 2}, 0);
      const before = {...events, spaces: new Map(Array.from({length: size}, (_, i) => [`existing-${i}`, {
        eventId: i % 2 ? 'screening' : 'concert', provenance: {actorId: `creator-${i}`, kind: kinds[i % 2]},
      }]))};
      const prior = capture(before);
      const requested = {id, eventId, provenance: {actorId, kind}};
      const argument = {...requested.provenance};
      const after = createSocialSpace(before, id, eventId, argument);
      assert.deepEqual(capture(before), prior);
      argument.actorId = 'changed'; argument.kind = kind === 'user' ? 'automated-agent' : 'user';
      const actual = capture(after);
      states.push({before: prior.spaces, after: actual.spaces, requested,
        events_before: prior.events, events_after: actual.events,
        communities_before: prior.communities, communities_after: actual.communities});
    }
console.log(JSON.stringify(states));
"""], cwd=HERE.parent, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        states = json.loads(result.stdout)
        self.assertEqual(len(states), 160)
        for number, state in enumerate(states):
            with self.subTest(case=number):
                self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))


    # @relation(RF-013)
    def test_actual_opening_successes_and_rejections_against_cel(self):
        document = yaml.safe_load((HERE / "social-spaces.yaml").read_text())
        env = Environment()
        success = compile_cel(document["constraints"]["open"])
        rejection = compile_cel(document["constraints"]["rejectOpen"])
        result = subprocess.run(
            ["node", "--input-type=module", "--eval", r"""
import assert from 'node:assert/strict';
import { createCommunity } from './domain/communities.ts';
import { incorporateEvent, scheduleEvent } from './domain/events.ts';
import { createSocialSpace, openSocialSpace } from './domain/social-spaces.ts';
const communities = createCommunity(new Map(), 'c', 'music');
let events = incorporateEvent({communities, events:new Map()}, 'e', 'c', 'event',
  {actorId:'event-owner', kind:'automated-agent'});
events = scheduleEvent(events, 'e', {start:100, end:200}, 0);
events = incorporateEvent(events, 'u', 'c', 'unscheduled', {actorId:'event-owner', kind:'user'});
const capture = s => ({
  spaces:[...s.spaces].map(([id,v])=>({id,...structuredClone(v)})),
  events:[...s.events].map(([id,v])=>({id,...structuredClone(v)})),
  communities:[...s.communities].map(([id,v])=>({id,...structuredClone(v)})),
});
const base = {...events, spaces:new Map([
  ['space',{eventId:'e',provenance:{actorId:'alice',kind:'user'}}],
  ['unscheduled',{eventId:'u',provenance:{actorId:'bot',kind:'automated-agent'}}],
])};
const states=[];
for (const openedAt of [-9007199254740991, 0, 99]) {
  const before=capture(base), after=openSocialSpace(base,'space',openedAt);
  states.push({valid:true, id:'space',eventId:'e',openedAt,before:before.spaces,after:capture(after).spaces,
    events_before:before.events,events_after:capture(after).events,
    communities_before:before.communities,communities_after:capture(after).communities});
}
const already=openSocialSpace(base,'space',1);
const requests=[['missing',0],['unscheduled',0],['space',1],['space',100],['space',101],['space',1.5],['space',9007199254740992]];
for (const [id,openedAt] of requests) {
  const beforeState=id==='space' && openedAt===1 ? already : base;
  const before=capture(beforeState);
  let rejected=false;
  try { openSocialSpace(beforeState,id,openedAt); }
  catch (error) { assert.equal(error.name,'Error'); rejected=true; }
  assert.equal(rejected,true,`expected rejection for ${id} at ${openedAt}`);
  const after=capture(beforeState);
  states.push({valid:false,error:'Error',id,openedAt,
    eventId:before.spaces.find(s=>s.id===id)?.eventId ?? (id==='unscheduled'?'u':'e'),
    before:before.spaces,after:after.spaces,events_before:before.events,events_after:after.events,
    communities_before:before.communities,communities_after:after.communities});
}
console.log(JSON.stringify(states));
"""], cwd=HERE.parent, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        states = json.loads(result.stdout)
        self.assertEqual(len(states), 10)
        for state in states:
            with self.subTest(state=state):
                oracle = success if state["valid"] else rejection
                self.assertTrue(bool(oracle.evaluate({"state": json_to_cel(state)})))

    # @relation(RF-011)
    # @relation(RN-006)
    def test_independence_cel_fixtures(self):
        program = self.program()
        communities = [dict(id="indie", theme="music"), dict(id="cinema", theme="film")]
        events = [dict(id="concert", communityId="indie", description="opaque",
                       provenance=dict(actorId="event-agent", kind="automated-agent"),
                       schedule=dict(start=1, end=2)),
                  dict(id="screening", communityId="cinema", description="opaque",
                       provenance=dict(actorId="event-human", kind="user"))]
        first = dict(id="first", eventId="concert", provenance=dict(actorId="alice", kind="user"))
        other = dict(id="other", eventId="screening", provenance=dict(actorId="agent", kind="automated-agent"))
        requested = {**first, "id": "fresh"}
        base = dict(before=[first, other], after=[first, other, requested], requested=requested,
                    events_before=events, events_after=events,
                    communities_before=communities, communities_after=communities)
        different = {**requested, "provenance": dict(actorId="bob", kind="user")}
        different_kind = {**requested, "provenance": dict(actorId="alice", kind="automated-agent")}
        second = {**first, "id": "second"}
        cases = [
            ("equal event and complete provenance", base, True),
            ("different creator same kind", {**base, "requested": different,
                                            "after": [first, other, different]}, True),
            ("same actor ID different kind", {**base, "requested": different_kind,
                                             "after": [first, other, different_kind]}, True),
            ("three equal-provenance spaces", {**base, "before": [first, second, other],
                                               "after": [first, second, other, requested]}, True),
            ("coalesced identical spaces", {**base, "after": [other, requested]}, False),
            ("earlier provenance overwritten", {**base, "after": [
                {**first, "provenance": different_kind["provenance"]}, other, requested]}, False),
            ("earlier association moved", {**base, "after": [
                {**first, "eventId": "screening"}, other, requested]}, False),
            ("unrelated space changed", {**base, "after": [first,
                {**other, "provenance": first["provenance"]}, requested]}, False),
        ]
        self.assertEqual(len(cases), 8)
        for name, state, expected in cases:
            with self.subTest(case=name):
                self.assertEqual(bool(program.evaluate({"state": json_to_cel(state)})), expected)

    # @relation(RF-011)
    # @relation(RN-006)
    def test_independent_sequence_results_against_cel(self):
        program = self.program()
        result = subprocess.run(
            ["node", "--input-type=module", "--eval", r"""
import assert from 'node:assert/strict';
import { createCommunity } from './domain/communities.ts';
import { incorporateEvent, scheduleEvent } from './domain/events.ts';
import { createSocialSpace } from './domain/social-spaces.ts';
const capture = snapshot => ({
  communities: [...snapshot.communities].map(([id, c]) => ({id, ...structuredClone(c)})),
  events: [...snapshot.events].map(([id, e]) => ({id, ...structuredClone(e)})),
  spaces: [...snapshot.spaces].map(([id, s]) => ({id, ...structuredClone(s)})),
});
const states = [];
for (const scheduled of [false, true]) for (const eventId of ['concert', 'screening'])
  for (const firstKind of ['user', 'automated-agent'])
    for (const nextKind of ['user', 'automated-agent']) for (const nextActor of ['same', 'different']) {
      const communities = createCommunity(createCommunity(new Map(), 'indie', 'music'), 'cinema', 'film');
      let events = incorporateEvent({communities, events: new Map()}, 'concert', 'indie', 'opaque',
        {actorId: 'event-agent', kind: 'automated-agent'});
      events = incorporateEvent(events, 'screening', 'cinema', 'opaque', {actorId: 'event-human', kind: 'user'});
      if (scheduled) events = scheduleEvent(events, 'concert', {start: 1, end: 2}, 0);
      let current = {...events, spaces: new Map()};
      const history = [{state: current, captured: capture(current)}];
      const otherEvent = eventId === 'concert' ? 'screening' : 'concert';
      const requests = [
        {id: 'other', eventId: otherEvent, provenance: {actorId: 'seed', kind: nextKind}},
        {id: 'a:b', eventId, provenance: {actorId: 'same', kind: firstKind}},
        {id: 'a', eventId, provenance: {actorId: nextActor, kind: nextKind}},
        {id: 'third', eventId, provenance: {actorId: 'same', kind: firstKind}},
      ];
      for (const requested of requests) {
        const prior = capture(current);
        const argument = {...requested.provenance};
        const after = createSocialSpace(current, requested.id, requested.eventId, argument);
        assert.deepEqual(capture(current), prior);
        argument.actorId = 'changed';
        argument.kind = argument.kind === 'user' ? 'automated-agent' : 'user';
        const actual = capture(after);
        for (const entry of history) assert.deepEqual(capture(entry.state), entry.captured);
        states.push({before: prior.spaces, after: actual.spaces, requested,
          events_before: prior.events, events_after: actual.events,
          communities_before: prior.communities, communities_after: actual.communities});
        current = after;
        history.push({state: current, captured: actual});
      }
      assert.equal(current.spaces.size, 4);
      for (const requested of requests) assert.deepEqual(current.spaces.get(requested.id),
        {eventId: requested.eventId, provenance: requested.provenance});
    }
console.log(JSON.stringify(states));
"""], cwd=HERE.parent, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        states = json.loads(result.stdout)
        self.assertEqual(len(states), 128)
        for number, state in enumerate(states):
            with self.subTest(case=number):
                self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))


class EventInterestSpecificationTests(unittest.TestCase):
    # @relation(RF-005)
    # @relation(RF-017)
    # @relation(RN-020)
    # @relation(RN-021)
    # @relation(RN-022)
    # @relation(DD-006)
    def test_scenarios_and_actual_implementation_against_cel(self):
        feature = Parser().parse((HERE / "event-interest.feature").read_text())
        tests = (HERE.parent / "domain/event-interest.test.ts").read_text()
        for child in feature["feature"]["children"]:
            self.assertIn(f"test('{child['scenario']['name']}'", tests)
        env = Environment()
        document = yaml.safe_load((HERE / "event-interest.yaml").read_text())
        programs = {key: compile_cel(value) for key, value in document["constraints"].items()}
        result = subprocess.run(["node", "--input-type=module", "--eval", r'''
import { expressEventInterest as add, inspectEventInterest as inspect } from './domain/event-interest.ts';
import { incorporateEvent, scheduleEvent } from './domain/events.ts';
import { createCommunity } from './domain/communities.ts';
const capture = s => ({...s, communities: [...s.communities].map(([id,c]) => ({id,...c})), events: [...s.events].map(([id,e]) => ({id,...e})), spaces: [...s.spaces]});
const frame = s => { const {interests, ...rest} = s; return rest; };
const states = [];
for (const ids of [['a','b'], ['', '__proto__']]) {
  let base = {communities: createCommunity(new Map(), '', ''), events: new Map()};
  for (const id of ids) base = incorporateEvent(base, id, '', '', {actorId: '', kind: 'user'});
  base = scheduleEvent(base, ids[1], {start: 1, end: 2}, 0);
  const pairs = ['', 'u'].flatMap(userId => ids.map(eventId => ({userId,eventId})));
  for (let mask=0; mask<16; mask++) for (const requested of [...pairs, {userId:'',eventId:'missing'}]) {
    const before = {...base, interests: pairs.filter((_,bit) => mask & (1<<bit)), subscriptions: [{userId:'subscriber',communityId:''}], spaces: new Map([['space',{eventId:ids[1]}]])};
    for (const operation of ['add','inspect']) {
      const prior = capture(before);
      let after = before, observed = false, error = 'none';
      try {
        if (operation === 'add') after = add(before, requested.userId, requested.eventId);
        else observed = inspect(before, requested.userId, requested.eventId);
      } catch (e) { error = e.constructor.name; }
      const actual = capture(after);
      if (JSON.stringify(capture(before)) !== JSON.stringify(prior)) throw new Error('Input mutation');
      states.push({kind: error === 'none' ? operation : 'reject', operation, error, observed, requested,
        before: prior.interests, after: actual.interests,
        events_before: prior.events, events_after: actual.events,
        frame_before: frame(prior), frame_after: frame(actual)});
    }
  }
}
console.log(JSON.stringify(states));
'''], cwd=HERE.parent, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        states = json.loads(result.stdout)
        self.assertEqual(len(states), 320)
        self.assertEqual(sum(s["kind"] == "reject" for s in states), 64)
        for state in states:
            program = programs[state["kind"]]
            self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))
            # Independently check the oracle detects lost unrelated state and pairs.
            changed = {**state, "frame_after": {}}
            self.assertFalse(bool(program.evaluate({"state": json_to_cel(changed)})))
        added = next(s for s in states if s["kind"] == "add" and not s["before"])
        for change in [{"after": []}, {"after": added["after"] * 2},
                       {"after": added["after"] + [{"userId": "extra", "eventId": "a"}]}]:
            self.assertFalse(bool(programs["add"].evaluate({"state": json_to_cel({**added, **change})})))
        inspected = next(s for s in states if s["kind"] == "inspect")
        self.assertFalse(bool(programs["inspect"].evaluate({"state": json_to_cel({**inspected, "observed": not inspected["observed"]})})))
        rejected = next(s for s in states if s["kind"] == "reject")
        self.assertFalse(bool(programs["reject"].evaluate({"state": json_to_cel({**rejected, "error": "none"})})))


class OwnershipSpecificationTests(unittest.TestCase):
    # @relation(RF-015)
    # @relation(RN-013)
    # @relation(RN-014)
    # @relation(RN-015)
    # @relation(RN-024)
    # @relation(DD-004)
    def test_scenarios_and_actual_implementation_against_cel(self):
        feature = Parser().parse((HERE / "ownership.feature").read_text())
        scenarios = [child["scenario"] for child in feature["feature"]["children"]]
        self.assertEqual(len(scenarios), 7)
        tests = (HERE.parent / "domain/ownership.test.ts").read_text()
        for scenario in scenarios:
            self.assertIn(f"test('{scenario['name']}'", tests)
        document = yaml.safe_load((HERE / "ownership.yaml").read_text())
        env = Environment()
        programs = {key: compile_cel(value)
                    for key, value in document["constraints"].items()}
        result = subprocess.run(["node", "--input-type=module", "--eval", r'''
import {inspectOwnership, hasLocalConfigurationAuthority,
  changeOwnedLocalCapabilitySelection} from './domain/ownership.ts';
const user = actorId => ({kind:'user', actorId});
const bot = actorId => ({kind:'automated-agent', actorId});
const capture = s => structuredClone({
  nodes: [...s.hierarchy].map(([id, n]) => ({id, parent:n.parent, configured:[...n.configured]})),
  frame: {...s, hierarchy:undefined, directOwners:[...s.directOwners]},
});
const states=[];
for (const owners of [
  [[user('same')], [bot('same')], [user('leaf'), bot('leaf')]],
  [[bot('same')], [user('same')], [bot('leaf')]],
  [[user(''),bot('')], [user('a:b')], [user('a'),bot('a')]],
  [[user('same'),user('same')], [user('same')], [bot('leaf'),bot('leaf')]],
]) {
  const base = {
    hierarchy:new Map([
      ['p',{parent:null,configured:new Set(['chat','map'])}],
      ['c',{parent:'p',configured:new Set(['chat','map'])}],
      ['s',{parent:'c',configured:new Set(['chat','map'])}],
      ['sibling',{parent:'c',configured:new Set(['chat','map'])}],
      ['other',{parent:'p',configured:new Set(['chat','map'])}],
      ['',{parent:'s',configured:new Set()}],
    ]),
    directOwners:new Map([['p',owners[0]],['c',owners[1]],['s',owners[2]],
      ['sibling',[user('sibling')]],['other',[bot('other')]],['',[bot('empty-leaf')]]]),
    spaces:[{id:'s',eventId:'event',provenance:user('creator')}],
    events:[{id:'event',provenance:bot('creator'),schedule:{start:10,end:20}}],
    communities:[{id:'c',theme:'music'}], subscriptions:[{userId:'fan',communityId:'c'}],
  };
  for (const empty of [false,true]) {
    if (empty) { base.hierarchy=new Map(); base.directOwners=new Map(); }
    for (const target of ['p','c','s','sibling','other','','missing'])
      for (const actor of [user('same'),bot('same'),user('leaf'),bot('leaf'),
        user('sibling'),bot('other'),user('creator'),bot('creator'),user(''),bot('')])
        for (const operation of ['inspect','membership','edit']) {
          const before=capture(base), request={actor,selection:new Set(
            target==='p' ? ['chat','map'] : target==='' ? [] : ['chat'])};
          const requestCapture=()=>({actor:{...actor},selection:[...request.selection]});
          const requestBefore=requestCapture();
          let after=base, error='none', direct=[], effective=[], observed=false;
          try {
            if (operation==='inspect') ({direct,effective}=inspectOwnership(base,target));
            else if (operation==='membership') observed=hasLocalConfigurationAuthority(base,target,actor);
            else after=changeOwnedLocalCapabilitySelection(base,target,actor,request.selection);
          } catch (e) { error=e.constructor.name; }
          const actual=capture(after);
          states.push({operation,error,target,actor,direct,effective,observed,
            selection:requestBefore.selection, nodes_before:before.nodes,nodes_after:actual.nodes,
            frame_before:before.frame,frame_after:actual.frame,
            input_before:before,input_after:capture(base),
            request_before:requestBefore,request_after:requestCapture()});
        }
  }
}
console.log(JSON.stringify(states));
'''], cwd=HERE.parent, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        states = json.loads(result.stdout)
        self.assertEqual(len(states), 1680)
        counts = {key: 0 for key in programs}
        samples = {}
        for state in states:
            # Independent path oracle reads explicit BEFORE data, not implementation observations.
            nodes = {n["id"]: n for n in state["nodes_before"]}
            owners = dict(state["frame_before"]["directOwners"])
            target = state["target"]
            state["exists"] = target in nodes
            state["local_owners"] = owners[target] if state["exists"] else []
            path_owners = []
            current = target
            while current in nodes:
                path_owners.extend(owners[current])
                current = nodes[current]["parent"]
            state["path_owners"] = path_owners
            key = "reject" if state["error"] != "none" else state["operation"]
            counts[key] += 1
            samples.setdefault(key, state)
            self.assertTrue(bool(programs[key].evaluate({"state": json_to_cel(state)})), state)
        self.assertEqual(counts, {"inspect": 240, "membership": 240, "edit": 54, "reject": 1146})
        # Mutations must fail: these test the predicates, not implementation rejection.
        for key, state in samples.items():
            for change in [{"input_after": {}}, {"request_after": {}}, {"error": "Unexpected"}]:
                self.assertFalse(bool(programs[key].evaluate({"state": json_to_cel({**state, **change})})))
        state = samples["inspect"]
        for change in [{"effective": []}, {"effective": state["effective"] * 2},
                       {"direct": []}, {"effective": [dict(kind="automated-agent", actorId="same")]}]:
            self.assertFalse(bool(programs["inspect"].evaluate({"state": json_to_cel({**state, **change})})))
        state = samples["membership"]
        self.assertFalse(bool(programs["membership"].evaluate({"state": json_to_cel(
            {**state, "observed": not state["observed"]})})))
        state = samples["edit"]
        for change in [{"frame_after": {}}, {"nodes_after": []},
                       {"nodes_after": [{**n, "configured": []} for n in state["nodes_after"]]},
                       {"actor": dict(kind="user", actorId="creator")}]:
            self.assertFalse(bool(programs["edit"].evaluate({"state": json_to_cel({**state, **change})})))


class RestrictedAccessSpecificationTests(unittest.TestCase):
    # @relation(RF-018)
    # @relation(RN-026)
    # @relation(DD-007)
    def programs(self):
        document = yaml.safe_load((HERE / "restricted-access.yaml").read_text())
        self.assertEqual(set(document), {"constraints"})
        self.assertEqual(set(document["constraints"]), {"eligibility", "transition", "reject"})
        env = Environment()
        return {key: compile_cel(source)
                for key, source in document["constraints"].items()}

    def test_gherkin_syntax_and_acceptance_names(self):
        feature = Parser().parse((HERE / "restricted-access.feature").read_text())
        scenarios = [child["scenario"] for child in feature["feature"]["children"]]
        tests = (HERE.parent / "domain" / "restricted-access.test.ts").read_text()
        self.assertEqual(len(scenarios), 4)
        for scenario in scenarios:
            self.assertGreaterEqual(len(scenario["steps"]), 5)
            self.assertIn(f"test('{scenario['name']}'", tests)

    def test_actual_implementation_against_independent_cel_oracle(self):
        programs = self.programs()
        result = subprocess.run(
            ["node", "--input-type=module", "--eval", r"""
import {issueInvitation as issue, acceptInvitation as accept,
  revokeInvitation as revoke, inspectAccessEligibility as inspect} from './domain/restricted-access.ts';
const human = actorId => ({kind: 'user', actorId});
const bot = actorId => ({kind: 'automated-agent', actorId});
const encode = value => JSON.parse(JSON.stringify(value, (_, v) =>
  v instanceof Map ? [...v] : v instanceof Set ? [...v] : v));
const states = [];
for (const policy of [undefined, 'open', 'invitation-only'])
 for (const status of [undefined, 'pending', 'accepted'])
 for (const user of ['guest', ''])
 for (const space of ['s', 'other', 'missing'])
 for (const actor of [human('local'), bot('local-bot'), human('root'), bot('root-bot'),
   human('local-bot'), bot('root'), human('guest'), human(''), human('stranger'), human('sibling')])
 for (const operation of ['inspect', 'issue', 'accept', 'revoke']) {
  const before = {
    spaces: new Map([['s', {eventId: 'e', provenance: human('creator')}],
      ['other', {eventId: 'e', provenance: bot('creator')}]]),
    hierarchy: new Map([['p', {parent: null, configured: new Set(['chat'])}],
      ['s', {parent: 'p', configured: new Set(['chat'])}],
      ['other', {parent: 'p', configured: new Set()}]]),
    directOwners: new Map([['p', [human('root'), bot('root-bot')]],
      ['s', [human('local'), bot('local-bot')]], ['other', [human('sibling')]]]),
    accessPolicies: new Map([['p', 'invitation-only'], ['other', 'invitation-only'],
      ...(policy ? [['s', policy]] : [])]),
    invitations: new Map([['s', new Map([['untouched', 'accepted'], ...(status ? [[user, status]] : [])])],
      ['other', new Map([['guest', 'pending']])]]),
    communities: new Map([['c', {theme: 'music'}]]), events: new Map([['e', {title: 'concert'}]]),
    subscriptions: [{userId: 'subscriber', communityId: 'c'}],
    participation: new Map([['other', ['participant']]]),
  };
  const original = encode(before);
  let after = before, eligible = false, error = 'none';
  try {
    if (operation === 'inspect') eligible = inspect(before, space, user);
    else if (operation === 'issue') after = issue(before, space, actor, user);
    else if (operation === 'revoke') after = revoke(before, space, actor, user);
    else after = accept(before, space, actor);
  } catch (e) { error = e.constructor === Error ? 'Error' : e.constructor.name; }
  states.push({operation, space, user, actor, eligible, error,
    before: original, after: encode(after), input: encode(before)});
 }
console.log(JSON.stringify(states));
"""], cwd=HERE.parent, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        states = json.loads(result.stdout)
        self.assertEqual(len(states), 2160)
        counts = {key: 0 for key in programs}
        samples = {}
        for state in states:
            before = state["before"]
            space = state["space"]
            actor = state["actor"]
            # Independently derive membership/authority from original supplied data.
            state["exists"] = space in dict(before["spaces"])
            state["user_actor"] = actor["kind"] == "user"
            hierarchy = dict(before["hierarchy"])
            owners = dict(before["directOwners"])
            current = space
            state["authorized"] = False
            while current in hierarchy:
                state["authorized"] |= actor in owners[current]
                current = hierarchy[current]["parent"]
            target_user = actor["actorId"] if state["operation"] == "accept" else state["user"]
            def status(snapshot):
                return dict(dict(snapshot["invitations"]).get(space, [])).get(target_user, "absent")
            def other(snapshot):
                return {s: {u: value for u, value in entries
                            if s != space or u != target_user}
                        for s, entries in snapshot["invitations"]
                        if any(s != space or u != target_user for u, _ in entries)}
            state["status_before"] = status(before)
            state["status_after"] = status(state["after"])
            state["status"] = state["status_before"]
            state["policy"] = dict(before["accessPolicies"]).get(space, "absent")
            state["frame_before"] = {k: v for k, v in before.items() if k != "invitations"}
            state["frame_after"] = {k: v for k, v in state["after"].items() if k != "invitations"}
            state["other_before"] = other(before)
            state["other_after"] = other(state["after"])
            key = "reject" if state["error"] != "none" else (
                "eligibility" if state["operation"] == "inspect" else "transition")
            counts[key] += 1
            samples.setdefault(key, state)
            self.assertTrue(bool(programs[key].evaluate({"state": json_to_cel(state)})), state)
        # 360 inspections; 252 owner management calls and 30 self-acceptances succeed.
        self.assertEqual(counts, {"eligibility": 360, "transition": 282, "reject": 1518})
        # Predicate mutation checks supplement, not replace, actual rejections above.
        for key, state in samples.items():
            changes = [{"after": {}}, {"error": "Unexpected"}] if key == "reject" else (
                [{"before": {}}, {"eligible": not state["eligible"]}] if key == "eligibility" else
                [{"input": {}}, {"frame_after": {}}, {"other_after": {}}, {"status_after": "invalid"}])
            for change in changes:
                self.assertFalse(bool(programs[key].evaluate({"state": json_to_cel({**state, **change})})))


if __name__ == "__main__":
    unittest.main(verbosity=2)
