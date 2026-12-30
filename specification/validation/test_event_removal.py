"""RF-007 structured and actual-implementation conformance checks."""
from .common import *
from .executable import (
    REGISTERED_OPERATIONS, VERIFIED_OPERATIONS, assert_registered_evidence,
    run_executable_conformance,
)

# @relation(RF-007, scope=range_start)
# @relation(RN-023, scope=range_start)


class EventRemovalSpecificationTests(unittest.TestCase):
    def test_contract_and_scenarios(self):
        document = yaml.safe_load((HERE / "event-removal.yaml").read_text())
        self.assertEqual(set(document["constraints"]), {"remove", "reject"})
        scenarios = validate_scenarios(HERE / "event-removal.feature", HERE.parent / "domain" / "event-removal.test.ts", minimum_steps=4)
        self.assertEqual(len(scenarios), 2)

    def test_actual_implementation_executable_cel_conformance(self):
        document = yaml.safe_load((HERE / "event-removal.yaml").read_text())
        count = run_executable_conformance(
            "RF-007", HERE.parent / "domain" / "event-removal.conformance.ts",
            document["constraints"],
        )
        self.assertEqual(count, 10)
        self.assertTrue(REGISTERED_OPERATIONS <= VERIFIED_OPERATIONS)

    def test_registered_operations_have_executable_evidence(self):
        assert_registered_evidence()


# @relation(RN-023, scope=range_end)
# @relation(RF-007, scope=range_end)
