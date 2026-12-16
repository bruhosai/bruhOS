"""A rub instruction must not plan the rest and report success.

No whitelist skill rubs, so "Rub the box and wave hello."
planning [wave] would seal a successful episode for rubbing that
never happened. The planner must return no plan instead, while
negated ("do not rub", "without rubbing") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Rub the box and wave hello.",
    "Rubbing the box, grab the red block.",
    "Put the red block in the box, then rub it.",
    "He rubs the box, wave hello.",
    "Give the box a rub and wave hello.",
    "Never wave, rub the box and grab the red block.",
    "Rub the box, then stand up.",
    "Rub the red block and kick the ball.",
    "Rubbing the box, follow the line.",
    "Rub the box and put the red block in the box.",
])
def test_rub_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not rub the box, wave hello.", ["wave()"]),
    ("Without rubbing the box, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never rub the box, wave hello.", ["wave()"]),
    ("Do not ever rub the box, wave hello.", ["wave()"]),
    ("Put the red block in the box.", ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rub():
    assert _plan("Stop rubbing.") == ["stop()"]
