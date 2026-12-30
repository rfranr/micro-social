"""Shared executable-conformance runner coverage and registration gate."""
from .common import *
from .executable import assert_registered_evidence


class ExecutableRunnerTests(unittest.TestCase):
    def test_registered_operation_requires_executable_evidence(self):
        with self.assertRaisesRegex(AssertionError, "RF-007"):
            assert_registered_evidence({"RF-007"}, set())
