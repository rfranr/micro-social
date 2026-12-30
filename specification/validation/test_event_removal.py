"""RF-007 structured contract checks."""
from .common import *


class EventRemovalSpecificationTests(unittest.TestCase):
    def test_contract_and_scenarios(self):
        document = yaml.safe_load((HERE / "event-removal.yaml").read_text())
        self.assertEqual(set(document["constraints"]), {"remove", "reject"})
        remove = compile_cel(document["constraints"]["remove"])
        reject = compile_cel(document["constraints"]["reject"])
        base = dict(reference=20, id="done", before=[dict(id="done", schedule=dict(end=20)),
                    dict(id="other")], after=[dict(id="other")],
                    interests_before=[dict(eventId="done"), dict(eventId="other")],
                    interests_after=[dict(eventId="other")], spaces_before=[], spaces_after=[],
                    communities_before=["c"], communities_after=["c"],
                    subscriptions_before=["s"], subscriptions_after=["s"],
                    history_before=["h"], history_after=["h"])
        self.assertTrue(bool(remove.evaluate({"state": json_to_cel(base)})))
        invalid = {**base, "reference": 19}
        self.assertTrue(bool(reject.evaluate({"state": json_to_cel({**invalid, "error": "Error", "after": invalid["before"]})})))
        scenarios = validate_scenarios(HERE / "event-removal.feature", HERE.parent / "domain" / "event-removal.test.ts", minimum_steps=4)
        self.assertEqual(len(scenarios), 2)
