"""A cook instruction must not plan the rest and report success.

No whitelist skill can cook, so planning the rest of the instruction
would seal a successful episode for cooking that never happened. The
planner must return no plan instead, while negated ("do not cook",
"without cooking") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Cook dinner and wave hello.', 'Cooking dinner, grab the red block.', 'Put the red block in the box, then cook dinner.', 'He cooks dinner, wave hello.', 'Never wave, cook dinner and grab the red block.', 'Cook dinner, then stand up.'])
def test_cook_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not cook dinner, wave hello.", ["wave()"]),
    ("Without cooking dinner, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never cook dinner, wave hello.", ["wave()"]),
    ("Do not ever cook dinner, wave hello.", ["wave()"]),
    ("Cannot cook dinner, wave hello.", ["wave()"]),
    ("Wave at the cook.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_cook():
    assert _plan("Stop cooking dinner.") == ["stop()"]
