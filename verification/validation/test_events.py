"""Verification tests."""
from .common import *


class EventSpecificationTests(unittest.TestCase):
    def test_rejection_predicate(self):
        document = yaml.safe_load((HERE / "events.yaml").read_text())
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
        return compile_cel(document["constraints"]["incorporate"])

    def test_gherkin_syntax_and_acceptance_names(self):
        scenarios = validate_scenarios(HERE / "events.feature", ROOT / "implementation/domain" / "events.test.ts", minimum_steps=5)
        self.assertEqual(len(scenarios), 4)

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
        states = run_node(r"""
import { createCommunity } from './implementation/domain/communities.ts';
import { incorporateEvent } from './implementation/domain/events.ts';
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
""")
        self.assertEqual(len(states), 120)
        for number, state in enumerate(states):
            with self.subTest(case=number):
                self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))
