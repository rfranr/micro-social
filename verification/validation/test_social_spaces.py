"""Verification tests."""
from .common import *


class SocialSpaceSpecificationTests(unittest.TestCase):
    def test_rejection_predicate(self):
        document = yaml.safe_load((HERE / "social-spaces.yaml").read_text())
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
        return compile_cel(document["constraints"]["create"])

    def test_gherkin_syntax_and_acceptance_names(self):
        scenarios = validate_scenarios(HERE / "social-spaces.feature", ROOT / "implementation/domain" / "social-spaces.test.ts", minimum_steps=5)
        self.assertEqual(len(scenarios), 9)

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
        states = run_node(r"""
import assert from 'node:assert/strict';
import { createCommunity } from './implementation/domain/communities.ts';
import { incorporateEvent, scheduleEvent } from './implementation/domain/events.ts';
import { createSocialSpace } from './implementation/domain/social-spaces.ts';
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
""")
        self.assertEqual(len(states), 160)
        for number, state in enumerate(states):
            with self.subTest(case=number):
                self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))


    # @relation(RF-013)
    def test_actual_opening_successes_and_rejections_against_cel(self):
        document = yaml.safe_load((HERE / "social-spaces.yaml").read_text())
        success = compile_cel(document["constraints"]["open"])
        rejection = compile_cel(document["constraints"]["rejectOpen"])
        states = run_node(r"""
import assert from 'node:assert/strict';
import { createCommunity } from './implementation/domain/communities.ts';
import { incorporateEvent, scheduleEvent } from './implementation/domain/events.ts';
import { createSocialSpace, openSocialSpace } from './implementation/domain/social-spaces.ts';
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
""")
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
        states = run_node(r"""
import assert from 'node:assert/strict';
import { createCommunity } from './implementation/domain/communities.ts';
import { incorporateEvent, scheduleEvent } from './implementation/domain/events.ts';
import { createSocialSpace } from './implementation/domain/social-spaces.ts';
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
""")
        self.assertEqual(len(states), 128)
        for number, state in enumerate(states):
            with self.subTest(case=number):
                self.assertTrue(bool(program.evaluate({"state": json_to_cel(state)})))
