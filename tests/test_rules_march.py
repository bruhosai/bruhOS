"""A march instruction must not plan the rest and report success.

No whitelist skill can march, so planning the rest of the instruction
would seal a successful episode for marching that never happened. The
planner must return no plan instead, while negated ("do not march",
"without marching") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "March to the red block and wave hello.",
    "Marching to the box, grab the red block.",
    "Put the red block in the box, then march back.",
    "He marches to the box, wave hello.",
    "Never wave, march to the box and grab the red block.",
    "March to the box, then stand up.",
])
def test_march_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not march to the box, wave hello.", ["wave()"]),
    ("Without marching to the box, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never march to the box, wave hello.", ["wave()"]),
    ("Do not ever march to the box, wave hello.", ["wave()"]),
    ("Cannot march to the box, wave hello.", ["wave()"]),
    ("Wave hello in March.", ["wave()"]),
    ("Grab the red block in March.", ["walk_toward(target=red_block)", "grab()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_march():
    assert _plan("Stop marching.") == ["stop()"]
