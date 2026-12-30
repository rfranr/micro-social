"""Shared helpers for specification verification tests."""
import json
from pathlib import Path
import re
import subprocess
import unittest

from celpy import Environment, json_to_cel
from gherkin.parser import Parser
import yaml

HERE = Path(__file__).resolve().parent.parent
UIDS = {"RF-014", "RN-009", "RN-010", "RN-011", "RN-012", "DD-003"}


def compile_cel(source):
    env = Environment()
    return env.program(env.compile(source))


def run_node(source, cwd=HERE.parent):
    result = subprocess.run(
        ["node", "--input-type=module", "--eval", source], cwd=cwd,
        capture_output=True, text=True, timeout=30,
    )
    if result.returncode != 0:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def run_node_file(path, cwd=HERE.parent):
    result = subprocess.run(
        ["node", str(path.resolve())], cwd=cwd,
        capture_output=True, text=True, timeout=30,
    )
    if result.returncode != 0:
        raise AssertionError(result.stderr)
    return json.loads(result.stdout)


def validate_scenarios(feature_path, test_path, minimum_steps=None):
    feature = Parser().parse(feature_path.read_text())
    scenarios = [child["scenario"] for child in feature["feature"]["children"]]
    tests = test_path.read_text()
    for scenario in scenarios:
        if minimum_steps is not None:
            if minimum_steps == 0:
                continue
            if minimum_steps < 0:
                raise ValueError("minimum_steps must be non-negative")
        if minimum_steps is not None and len(scenario["steps"]) < minimum_steps:
            raise AssertionError(f"Scenario has too few steps: {scenario['name']}")
        if f"test('{scenario['name']}'" not in tests:
            raise AssertionError(f"Missing acceptance test: {scenario['name']}")
    return scenarios
