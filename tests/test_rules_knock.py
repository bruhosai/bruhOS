"""A knock instruction must not plan the rest and report success.

No whitelist skill knocks, so "Knock on the box and wave hello."
planning [wave] would seal a successful episode for knocking that
never happened. The planner must return no plan instead, while
negated ("do not knock", "without knocking") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Knock on the box and wave hello.",
    "Knocking on the box, grab the red block.",
    "Put the red block in the box, then knock on it.",
    "He knocks on the box, wave hello.",
    "Give the box a knock and wave hello.",
    "Never wave, knock on the box and grab the red block.",
    "Knock on the box, then stand up.",
    "Knock the red block over and kick the ball.",
    "Knocking on the box, follow the line.",
    "Knock on the box and put the red block in the box.",
])
def test_knock_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not knock on the box, wave hello.", ["wave()"]),
    ("Without knocking on the box, grab the red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Never knock on the box, wave hello.", ["wave()"]),
    ("Do not ever knock on the box, wave hello.", ["wave()"]),
    ("Put the red block in the box.",
     ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_knock():
    assert _plan("Stop knocking.") == ["stop()"]
