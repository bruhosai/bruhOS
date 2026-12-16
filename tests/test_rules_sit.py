"""A sit instruction must not plan the rest and report success.

No whitelist skill can sit, so planning the rest of the instruction
would seal a successful episode for sitting that never happened. The
planner must return no plan instead, while negated ("do not sit",
"without sitting") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Sit down and wave hello.",
    "Sitting down, grab the red block.",
    "Put the red block in the box, then sit down.",
    "He sits down, wave hello.",
    "Never wave, sit down and grab the red block.",
    "Sit down, then stand up."
])
def test_sit_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not sit down, wave hello.", ["wave()"]),
    ("Without sitting down, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never sit down, wave hello.", ["wave()"]),
    ("Do not ever sit down, wave hello.", ["wave()"]),
    ("Cannot sit down, wave hello.", ["wave()"]),
    ("Grab the red block sitting in the box.", ["walk_toward(target=red_block)", "grab()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sit():
    assert _plan("Stop sitting.") == ["stop()"]
