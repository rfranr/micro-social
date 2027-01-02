"""Verification tests."""
from .common import *


class EventInterestSpecificationTests(unittest.TestCase):
    # @relation(RF-005)
    # @relation(RF-017)
    # @relation(RN-020)
    # @relation(RN-021)
    # @relation(RN-022)
    # @relation(DD-006)
    def test_scenarios_and_actual_implementation_against_cel(self):
        validate_scenarios(HERE / "event-interest.feature", ROOT / "implementation/domain" / "event-interest.test.ts")
        document = yaml.safe_load((HERE / "event-interest.yaml").read_text())
        programs = {key: compile_cel(value) for key, value in document["constraints"].items()}
        states = run_node(r"""
import { expressEventInterest as add, inspectEventInterest as inspect } from './implementation/domain/event-interest.ts';
import { incorporateEvent, scheduleEvent } from './implementation/domain/events.ts';
import { createCommunity } from './implementation/domain/communities.ts';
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
""")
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
