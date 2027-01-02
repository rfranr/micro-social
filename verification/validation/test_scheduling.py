"""Verification tests."""
from .common import *


class SchedulingSpecificationTests(unittest.TestCase):
    # @relation(RF-010)
    def program(self):
        document = yaml.safe_load((HERE / "scheduling.yaml").read_text())
        self.assertEqual(set(document), {"constraints"})
        self.assertEqual(set(document["constraints"]), {"schedule", "reject"})
        return compile_cel(document["constraints"]["schedule"])

    def test_gherkin_syntax_and_acceptance_names(self):
        scenarios = validate_scenarios(HERE / "scheduling.feature", ROOT / "implementation/domain" / "scheduling.test.ts", minimum_steps=5)
        self.assertEqual(len(scenarios), 4)

    def test_actual_rejections_against_cel(self):
        expression = yaml.safe_load((HERE / "scheduling.yaml").read_text())["constraints"]["reject"]
        program = compile_cel(expression)
        states = run_node(r"""
import assert from 'node:assert/strict';
import { scheduleEvent } from './implementation/domain/events.ts';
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
""")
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
        event_document = yaml.safe_load((HERE / "events.yaml").read_text())
        incorporation = compile_cel(event_document["constraints"]["incorporate"])
        states = run_node(r"""
import assert from 'node:assert/strict';
import { createCommunity } from './implementation/domain/communities.ts';
import { incorporateEvent, scheduleEvent } from './implementation/domain/events.ts';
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
""")
        self.assertEqual(len(states["schedule"]), 40)
        self.assertEqual(len(states["incorporate"]), 20)
        for operation, oracle in [("schedule", program), ("incorporate", incorporation)]:
            for number, state in enumerate(states[operation]):
                with self.subTest(operation=operation, case=number):
                    self.assertTrue(bool(oracle.evaluate({"state": json_to_cel(state)})))
