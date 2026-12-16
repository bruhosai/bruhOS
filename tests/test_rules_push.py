"""A push instruction must not plan the rest and report success.

No whitelist skill can push, so planning the rest of the instruction
would seal a successful episode for pushing that never happened. The
planner must return no plan instead, while negated ("do not push",
"without pushing") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Push the box and wave hello.",
    "Pushing the red ball, grab the red block.",
    "Put the red block in the box, then push it.",
    "He pushes the box, wave hello.",
    "Never wave, push the box and grab the red block.",
    "Push the box, then stand up."
])
def test_push_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not push the box, wave hello.", ["wave()"]),
    ("Without pushing the box, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never push the box, wave hello.", ["wave()"]),
    ("Do not ever push the box, wave hello.", ["wave()"]),
    ("Cannot push the box, wave hello.", ["wave()"]),
    ("Grab the red block next to the push pin.", ["walk_toward(target=red_block)", "grab()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_push():
    assert _plan("Stop pushing.") == ["stop()"]
