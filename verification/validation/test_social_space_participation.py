"""Verification tests."""
from .common import *


class SocialSpaceParticipationSpecificationTests(unittest.TestCase):
    # @relation(RF-006)
    # @relation(RN-016)
    # @relation(RN-017)
    # @relation(RN-018)
    # @relation(RN-022)
    # @relation(DD-002)
    # @relation(DD-003)
    # @relation(DD-006)
    # @relation(DD-007)
    def programs(self):
        document = yaml.safe_load((HERE / "social-space-participation.yaml").read_text())
        return {key: compile_cel(source) for key, source in document["constraints"].items()}

    def test_gherkin_syntax_and_acceptance_names(self):
        scenarios = validate_scenarios(HERE / "social-space-participation.feature",
                                       ROOT / "implementation/domain" / "social-space-participation.test.ts",
                                       minimum_steps=3)
        self.assertEqual(len(scenarios), 6)

    def test_actual_implementation_against_independent_cel_oracle(self):
        programs = self.programs()
        states = run_node(r"""
import {joinSocialSpace as join, leaveSocialSpace as leave,
  assertContextualCapabilityUse as use} from './implementation/domain/social-space-participation.ts';
const encode = value => JSON.parse(JSON.stringify(value, (_, v) =>
  v instanceof Map ? [...v] : v instanceof Set ? [...v] : v));
const states = [];
for (const exists of [true, false]) for (const opened of [true, false])
 for (const access of [true, false]) for (const participates of [true, false])
  for (const effective of [true, false]) for (const operation of ['join', 'leave', 'use']) {
   const before = {
    communities: new Map([['c', {theme:'music'}]]), events: new Map([['e', {communityId:'c', description:'show', provenance:{kind:'user',actorId:'creator'}}]]),
    spaces: (() => { const result = new Map();
      result.set(exists ? 's' : 'other', {eventId:'e', provenance:{kind:'user',actorId:'creator'},
        ...(opened ? {openedAt:10} : {})}); return result; })(),
    hierarchy: new Map([['root',{parent:null,configured:new Set(effective ? ['chat'] : [])}],
      ['s',{parent:'root',configured:new Set(['chat'])}]]),
    directOwners: new Map([['root',[{kind:'user',actorId:'guest'}]],['s',[]]]),
    accessPolicies: access ? new Map() : new Map([['s','invitation-only']]),
    invitations: access ? new Map() : new Map([['s',new Map([['guest','pending']])]]),
    participation: new Map(participates ? [['s',new Set(['guest'])]] : []),
    subscriptions:[{userId:'guest',communityId:'c'}], interests:[{userId:'guest',eventId:'e'}], extra:{keep:true},
   };
   const input = encode(before); let after = before, error = 'none';
   try {
    if (operation === 'join') after = join(before,'s','guest');
    else if (operation === 'leave') after = leave(before, exists ? 's' : 'missing','guest');
    else use(before, exists ? 's' : 'missing','guest','chat');
   } catch (e) { error = e.constructor === Error ? 'Error' : e.constructor.name; }
   const oldPairs = [...(before.participation.get('s') || [])].sort();
   const newPairs = [...(after.participation.get('s') || [])].sort();
   const oldOther = [...(before.participation.get('other') || [])].sort();
   const newOther = [...(after.participation.get('other') || [])].sort();
   const strip = value => { const {participation:_p, ...frame} = value; return frame; };
   const canUse = exists && participates && access && effective;
   states.push({operation, space_exists:exists, opened, access, participates, effective,
      error, input, before:input, after:encode(after), frame_before:encode(strip(before)),
      frame_after:encode(strip(after)), target_pairs_before:oldPairs,target_pairs_after:newPairs,
      target_pairs_after_size:newPairs.length,target_pairs_after_unique_size:new Set(newPairs).size,
      other_pairs_before:oldOther,other_pairs_after:newOther,
      was_participant:participates, user:'guest',
   });
  }
function dict(pairs) { return new Map(pairs); }
console.log(JSON.stringify(states));
""")
        self.assertEqual(len(states), 96)
        counts = {key: 0 for key in programs}
        for state in states:
            if state["operation"] == "use":
                state["participates"] = state["space_exists"] and state["participates"]
                state["effective"] = state["space_exists"] and state["effective"]
                key = "use"
            elif state["operation"] == "join" and state["space_exists"] and state["opened"] and state["access"]:
                key = "join"
            elif state["operation"] == "leave" and state["space_exists"]:
                key = "leave"
            else:
                key = "reject"
            counts[key] += 1
            self.assertTrue(bool(programs[key].evaluate({"state": json_to_cel(state)})), state)
        self.assertEqual(sum(counts.values()), 96)

    def test_traceability_ranges(self):
        expected = {"RF-006", "RN-016", "RN-017", "RN-018", "RN-022",
                    "DD-002", "DD-003", "DD-006", "DD-007"}
        for filename in ("social-space-participation.feature", "social-space-participation.yaml",
                         "../../implementation/domain/social-space-participation.ts",
                         "../../implementation/domain/social-space-participation.test.ts"):
            markers = re.findall(r"@relation\(([\w-]+), scope=(range_start|range_end)\)",
                                 (HERE / filename).read_text())
            self.assertEqual(len(markers), 2 * len(expected), filename)
            self.assertEqual({uid for uid, kind in markers if kind == "range_start"}, expected)
            stack = []
            for uid, kind in markers:
                if kind == "range_start":
                    stack.append(uid)
                else:
                    self.assertEqual(stack.pop(), uid)
            self.assertEqual(stack, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
