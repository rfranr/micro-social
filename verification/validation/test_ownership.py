"""Verification tests."""
from .common import *


class OwnershipSpecificationTests(unittest.TestCase):
    # @relation(RF-015)
    # @relation(RN-013)
    # @relation(RN-014)
    # @relation(RN-015)
    # @relation(RN-024)
    # @relation(DD-004)
    def test_scenarios_and_actual_implementation_against_cel(self):
        scenarios = validate_scenarios(HERE / "ownership.feature", ROOT / "implementation/domain" / "ownership.test.ts")
        self.assertEqual(len(scenarios), 7)
        tests = (ROOT / "implementation/domain/ownership.test.ts").read_text()
        for scenario in scenarios:
            self.assertIn(f"test('{scenario['name']}'", tests)
        document = yaml.safe_load((HERE / "ownership.yaml").read_text())
        programs = {key: compile_cel(value)
                    for key, value in document["constraints"].items()}
        states = run_node(r"""
import {inspectOwnership, hasLocalConfigurationAuthority,
  changeOwnedLocalCapabilitySelection} from './implementation/domain/ownership.ts';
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
""")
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
