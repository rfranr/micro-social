"""Verification tests."""
from .common import *


class RestrictedAccessSpecificationTests(unittest.TestCase):
    # @relation(RF-018)
    # @relation(RN-026)
    # @relation(DD-007)
    def programs(self):
        document = yaml.safe_load((HERE / "restricted-access.yaml").read_text())
        self.assertEqual(set(document), {"constraints"})
        self.assertEqual(set(document["constraints"]), {"eligibility", "transition", "reject"})
        return {key: compile_cel(source)
                for key, source in document["constraints"].items()}

    def test_gherkin_syntax_and_acceptance_names(self):
        scenarios = validate_scenarios(HERE / "restricted-access.feature", ROOT / "implementation/domain" / "restricted-access.test.ts", minimum_steps=5)
        self.assertEqual(len(scenarios), 4)

    def test_actual_implementation_against_independent_cel_oracle(self):
        programs = self.programs()
        states = run_node(r"""
import {issueInvitation as issue, acceptInvitation as accept,
  revokeInvitation as revoke, inspectAccessEligibility as inspect} from './implementation/domain/restricted-access.ts';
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
""")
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
