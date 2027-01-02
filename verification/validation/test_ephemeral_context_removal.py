"""RF-008 artifact checks; mandatory actual CEL execution is native."""
from .common import *

# @relation(RF-008, scope=range_start)
# @relation(RF-016, scope=range_start)
# @relation(DD-002, scope=range_start)


class EphemeralContextRemovalSpecificationTests(unittest.TestCase):
    def test_contract_and_scenarios(self):
        document = yaml.safe_load((HERE / "ephemeral-context-removal.yaml").read_text())
        self.assertEqual(set(document["constraints"]), {"remove", "reject"})
        scenarios = validate_scenarios(
            HERE / "ephemeral-context-removal.feature",
            ROOT / "implementation/domain" / "ephemeral-context-removal.test.ts", minimum_steps=4)
        self.assertEqual(len(scenarios), 2)

# @relation(DD-002, scope=range_end)
# @relation(RF-016, scope=range_end)
# @relation(RF-008, scope=range_end)
