"""Verification tests."""
from .common import *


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
        return {name: compile_cel(source)
                for name, source in document["constraints"].items()}

    def test_gherkin_syntax_and_acceptance_names(self):
        scenarios = validate_scenarios(HERE / "subscriptions.feature", ROOT / "implementation/domain" / "subscriptions.test.ts", minimum_steps=5)
        self.assertEqual(len(scenarios), 4)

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
        actual = run_node(r"""
import { createCommunity } from './implementation/domain/communities.ts';
import { subscribeToCommunity as subscribe, inspectSubscription as inspect } from './implementation/domain/subscriptions.ts';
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
""")
        self.assertEqual(len(actual["subscriptions"]), 128)
        self.assertEqual(len(actual["inspections"]), 512)
        for operation, states in (("subscribe", actual["subscriptions"]),
                                  ("inspect", actual["inspections"])):
            for number, state in enumerate(states):
                with self.subTest(operation=operation, case=number):
                    self.assertTrue(bool(programs[operation].evaluate({"state": json_to_cel(state)})))
