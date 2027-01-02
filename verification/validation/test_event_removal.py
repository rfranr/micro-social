"""RF-007 artifact checks; mandatory native execution is in npm test:spec."""
from .common import *

# @relation(RF-007, scope=range_start)
# @relation(RN-023, scope=range_start)


class EventRemovalSpecificationTests(unittest.TestCase):
    def test_contract_and_scenarios(self):
        document = yaml.safe_load((HERE / "event-removal.yaml").read_text())
        self.assertEqual(set(document["constraints"]), {"remove", "reject"})
        scenarios = validate_scenarios(HERE / "event-removal.feature", ROOT / "implementation/domain" / "event-removal.test.ts", minimum_steps=4)
        self.assertEqual(len(scenarios), 2)

# @relation(RN-023, scope=range_end)
# @relation(RF-007, scope=range_end)
