"""A shove instruction must not plan the rest and report success.

No whitelist skill shoves, so "Shove the red block and wave hello."
planning [wave] would seal a successful episode for shoving that
never happened. The planner must return no plan instead, while
negated ("do not shove", "without shoving") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Shove the red block and wave hello.",
    "Shoving the box, grab the red block.",
    "Put the red block in the box, then shove it.",
    "He shoves the box, wave hello.",
    "Give the red block a shove and wave hello.",
    "Never wave, shove the box and grab the red block.",
    "Shove the box, then stand up.",
    "Shove the red block and kick the ball.",
    "Shoving the red block, follow the line.",
    "Shove the box and put the red block in the box.",
])
def test_shove_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not shove the red block, wave hello.", ["wave()"]),
    ("Without shoving the box, grab the red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Never shove the box, wave hello.", ["wave()"]),
    ("Do not ever shove the box, wave hello.", ["wave()"]),
    ("Put the red block in the box.",
     ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_shove():
    assert _plan("Stop shoving.") == ["stop()"]
