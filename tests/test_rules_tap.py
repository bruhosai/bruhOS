"""A tap instruction must not plan the rest and report success.

No whitelist skill taps, so "Tap the red block and wave hello."
planning [wave] would seal a successful episode for tapping that
never happened. The planner must return no plan instead, while
negated ("do not tap", "without tapping") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Tap the red block and wave hello.",
    "Tapping the box, grab the red block.",
    "Put the red block in the box, then tap it.",
    "He taps the box, wave hello.",
    "Give the red block a tap and wave hello.",
    "Never wave, tap the box and grab the red block.",
    "Tap the box, then stand up.",
    "Tap the red block and kick the ball.",
    "Tapping the red block, follow the line.",
    "Tap the box and put the red block in the box.",
])
def test_tap_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not tap the red block, wave hello.", ["wave()"]),
    ("Without tapping the box, grab the red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Never tap the box, wave hello.", ["wave()"]),
    ("Do not ever tap the box, wave hello.", ["wave()"]),
    ("Put the red block in the box.",
     ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tap():
    assert _plan("Stop tapping.") == ["stop()"]
