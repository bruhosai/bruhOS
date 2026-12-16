"""A nudge instruction must not plan the rest and report success.

No whitelist skill nudges, so "Nudge the red block and wave hello."
planning [wave] would seal a successful episode for nudging that
never happened. The planner must return no plan instead, while
negated ("do not nudge", "without nudging") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Nudge the red block and wave hello.",
    "Nudging the box, grab the red block.",
    "Put the red block in the box, then nudge it.",
    "He nudges the box, wave hello.",
    "Give the red block a nudge and wave hello.",
    "Never wave, nudge the box and grab the red block.",
    "Nudge the box, then stand up.",
    "Nudge the red block and kick the ball.",
    "Nudging the red block, follow the line.",
    "Nudge the box and put the red block in the box.",
])
def test_nudge_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not nudge the red block, wave hello.", ["wave()"]),
    ("Without nudging the box, grab the red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Never nudge the box, wave hello.", ["wave()"]),
    ("Do not ever nudge the box, wave hello.", ["wave()"]),
    ("Put the red block in the box.",
     ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_nudge():
    assert _plan("Stop nudging.") == ["stop()"]
