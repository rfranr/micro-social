"""Run actual Node operations and check their captured outcomes with CEL."""
import json

from celpy import json_to_cel

from .common import compile_cel, run_node

# Add an operation here when its executable conformance evidence is required.
REGISTERED_OPERATIONS: set[str] = {"RF-007"}
VERIFIED_OPERATIONS: set[str] = set()


def assert_registered_evidence(required=None, verified=None):
    registered = REGISTERED_OPERATIONS if required is None else set(required)
    evidence = VERIFIED_OPERATIONS if verified is None else set(verified)
    missing = registered - evidence
    if missing:
        raise AssertionError(f"Missing executable conformance evidence: {sorted(missing)}")


def run_executable_conformance(uid, cases, node_source, constraints):
    """Invoke a Node adapter once, then evaluate its actual captures against CEL.

    Cases contain only JSON-serializable inputs and an expected contract selector
    (remove/reject); observed before/after/result/exception data comes only from
    the Node adapter executing the implementation.
    """
    if uid not in REGISTERED_OPERATIONS:
        raise AssertionError(f"Unregistered executable conformance operation: {uid}")
    if not cases:
        raise AssertionError(f"No executable conformance cases for {uid}")
    source = f"const cases = {json.dumps(cases, allow_nan=False)};\n{node_source}"
    observed = run_node(source)
    if not isinstance(observed, list) or len(observed) != len(cases):
        raise AssertionError(f"{uid}: Node returned an incomplete observation list")
    programs = {name: compile_cel(expression) for name, expression in constraints.items()}
    for index, (case, record) in enumerate(zip(cases, observed, strict=True)):
        if case.get("expected") not in programs:
            raise AssertionError(f"{uid} case {index}: unknown expected contract")
        required = {"input_before", "input_after", "returned", "exception", "state"}
        if not isinstance(record, dict) or set(record) != required:
            raise AssertionError(f"{uid} case {index}: incomplete actual observation")
        state = record["state"]
        if not isinstance(state, dict):
            raise AssertionError(f"{uid} case {index}: missing actual CEL state")
        if state.get("input_before") != record["input_before"] or state.get("input_after") != record["input_after"]:
            raise AssertionError(f"{uid} case {index}: CEL state does not match captured input frames")
        actual_return = record["returned"] if record["returned"] is not None else {}
        actual_exception = record["exception"]["name"] if record["exception"] is not None else ""
        if state.get("returned") != actual_return or state.get("exception") != actual_exception:
            raise AssertionError(f"{uid} case {index}: CEL state does not match returned state/exception")
        if not bool(programs[case["expected"]].evaluate({"state": json_to_cel(state)})):
            raise AssertionError(f"{uid} case {index} ({case.get('name', 'unnamed')}): actual outcome violates CEL")
    VERIFIED_OPERATIONS.add(uid)
    return len(cases)
