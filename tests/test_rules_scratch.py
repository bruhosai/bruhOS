"""A scratch instruction must not plan the rest and report success.

No whitelist skill can scratch, so planning the rest of the instruction
would seal a successful episode for scratching that never happened. The
planner must return no plan instead, while negated ("do not scratch",
"without scratching") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Scratch my back and wave hello.', 'Scratching my back, grab the red block.', 'Put the red block in the box, then scratch my back.', 'He scratches my back, wave hello.', 'Never wave, scratch my back and grab the red block.', 'Scratch my back, then stand up.'])
def test_scratch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not scratch my back, wave hello.", ["wave()"]),
    ("Without scratching my back, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never scratch my back, wave hello.", ["wave()"]),
    ("Do not ever scratch my back, wave hello.", ["wave()"]),
    ("Cannot scratch my back, wave hello.", ["wave()"]),
    ("Start from scratch and wave.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_scratch():
    assert _plan("Stop scratching my back.") == ["stop()"]
