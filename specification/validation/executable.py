"""Run actual Node operations and check their captured outcomes with CEL."""
from pathlib import Path

from celpy import json_to_cel

from .common import compile_cel, run_node_file

# Add an operation here when its executable conformance evidence is required.
REGISTERED_OPERATIONS: set[str] = {"RF-007"}
VERIFIED_OPERATIONS: set[str] = set()


def assert_registered_evidence(required=None, verified=None):
    registered = REGISTERED_OPERATIONS if required is None else set(required)
    evidence = VERIFIED_OPERATIONS if verified is None else set(verified)
    missing = registered - evidence
    if missing:
        raise AssertionError(f"Missing executable conformance evidence: {sorted(missing)}")


def run_executable_conformance(uid, adapter_path: Path, constraints):
    """Run the typed Node adapter and evaluate its stdout observations with CEL."""
    if uid not in REGISTERED_OPERATIONS:
        raise AssertionError(f"Unregistered executable conformance operation: {uid}")
    observed = run_node_file(adapter_path)
    if not isinstance(observed, list) or not observed:
        raise AssertionError(f"{uid}: Node returned no observations")
    programs = {name: compile_cel(expression) for name, expression in constraints.items()}
    for index, record in enumerate(observed):
        if not isinstance(record, dict) or record.get("expected") not in programs:
            raise AssertionError(f"{uid} case {index}: unknown expected contract")
        required = {"name", "expected", "input_before", "input_after", "returned", "exception", "state"}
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
        if not bool(programs[record["expected"]].evaluate({"state": json_to_cel(state)})):
            raise AssertionError(f"{uid} case {index} ({record.get('name', 'unnamed')}): actual outcome violates CEL")
    VERIFIED_OPERATIONS.add(uid)
    return len(observed)
