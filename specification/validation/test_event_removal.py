"""RF-007 structured and actual-implementation conformance checks."""
from .common import *
from .executable import (
    REGISTERED_OPERATIONS, VERIFIED_OPERATIONS, assert_registered_evidence,
    run_executable_conformance,
)


class EventRemovalSpecificationTests(unittest.TestCase):
    def test_contract_and_scenarios(self):
        document = yaml.safe_load((HERE / "event-removal.yaml").read_text())
        self.assertEqual(set(document["constraints"]), {"remove", "reject"})
        scenarios = validate_scenarios(HERE / "event-removal.feature", HERE.parent / "domain" / "event-removal.test.ts", minimum_steps=4)
        self.assertEqual(len(scenarios), 2)

    def test_actual_implementation_executable_cel_conformance(self):
        document = yaml.safe_load((HERE / "event-removal.yaml").read_text())
        cases = []
        def add(name, expected, *, reference=20, target=True, scheduled=True, space=False):
            events = []
            if target:
                event = dict(id="done", communityId="community", description="completed",
                             provenance=dict(actorId="host", kind="user"))
                if scheduled:
                    event["schedule"] = dict(start=10, end=20)
                events.append(event)
            events.append(dict(id="other", communityId="community", description="retained",
                               provenance=dict(actorId="agent", kind="automated-agent"),
                               schedule=dict(start=30, end=40)))
            cases.append({"name": name, "expected": expected, "input": {
                "id": "done", "reference": reference, "events": events,
                "interests": [dict(userId="alice", eventId="done"), dict(userId="bob", eventId="other")],
                "spaces": ([dict(id="space", eventId="done", provenance=dict(actorId="host", kind="user"))]
                           if space else []),
                "communities": [dict(id="community", theme="retained")],
                "subscriptions": [dict(userId="alice", communityId="community")],
                "history": [dict(userId="alice", summary="retained")],
            }})
        add("inclusive end boundary", "remove", reference=20)
        add("later safe-integer reference boundary", "remove", reference=9007199254740991)
        add("missing event", "reject", target=False)
        add("unscheduled event", "reject", scheduled=False)
        add("event not yet ended", "reject", reference=19)
        add("fractional reference", "reject", reference=19.5)
        add("unsafe reference", "reject", reference=9007199254740992)
        add("NaN reference", "reject", reference="NaN")
        add("infinite reference", "reject", reference="Infinity")
        add("associated social space", "reject", space=True)

        node_source = r"""
import { removeCompletedEvent } from './domain/event-removal.ts';
const encodeInstant = value => value === 'NaN' ? Number.NaN : value === 'Infinity' ? Number.POSITIVE_INFINITY : value;
const capture = snapshot => ({
  communities: [...snapshot.communities].map(([id, value]) => ({id, ...structuredClone(value)})),
  events: [...snapshot.events].map(([id, value]) => ({id, ...structuredClone(value)})),
  interests: structuredClone(snapshot.interests),
  spaces: [...snapshot.spaces].map(([id, value]) => ({id, ...structuredClone(value)})),
  subscriptions: structuredClone(snapshot.subscriptions),
  history: structuredClone(snapshot.history),
});
const results = cases.map(test => {
  const input = test.input;
  const before = {
    communities: new Map(input.communities.map(({id, ...value}) => [id, value])),
    events: new Map(input.events.map(({id, ...value}) => [id, value])),
    interests: structuredClone(input.interests),
    spaces: new Map(input.spaces.map(({id, ...value}) => [id, value])),
    subscriptions: structuredClone(input.subscriptions),
    history: structuredClone(input.history),
  };
  const inputBefore = capture(before);
  let returned = null;
  let exception = null;
  try { returned = removeCompletedEvent(before, input.id, encodeInstant(input.reference)); }
  catch (error) { exception = {name: error?.name ?? typeof error, message: String(error?.message ?? error)}; }
  const inputAfter = capture(before);
  const returnedCapture = returned === null ? null : capture(returned);
  const beforeEvents = inputBefore.events;
  const afterEvents = returnedCapture ? returnedCapture.events : inputAfter.events;
  const state = {
    id: input.id, reference: encodeInstant(input.reference), before: beforeEvents,
    after: afterEvents, input_before: inputBefore, input_after: inputAfter,
    returned: returnedCapture ?? {}, exception: exception?.name ?? '', error: exception?.name ?? null,
    interests_before: inputBefore.interests,
    interests_after: returnedCapture ? returnedCapture.interests : inputAfter.interests,
    spaces_before: inputBefore.spaces, spaces_after: returnedCapture ? returnedCapture.spaces : inputAfter.spaces,
    communities_before: inputBefore.communities,
    communities_after: returnedCapture ? returnedCapture.communities : inputAfter.communities,
    subscriptions_before: inputBefore.subscriptions,
    subscriptions_after: returnedCapture ? returnedCapture.subscriptions : inputAfter.subscriptions,
    history_before: inputBefore.history, history_after: returnedCapture ? returnedCapture.history : inputAfter.history,
  };
  return {input_before: inputBefore, input_after: inputAfter, returned: returnedCapture, exception, state};
});
console.log(JSON.stringify(results));
"""
        count = run_executable_conformance(
            "RF-007", cases, node_source, document["constraints"],
        )
        self.assertEqual(count, 10)
        self.assertTrue(REGISTERED_OPERATIONS <= VERIFIED_OPERATIONS)

    def test_registered_operations_have_executable_evidence(self):
        assert_registered_evidence()
