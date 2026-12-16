"""A tug/haul instruction must not plan the rest and report success.

No whitelist skill tugs or hauls, so "Tug the red block and wave
hello." planning [wave] would seal a successful episode for tugging
that never happened. The planner must return no plan instead, while
negated ("do not tug", "without hauling") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Tug the red block and wave hello.",
    "Hauling the rope, grab the red block.",
    "Put the red block in the box, then tug it.",
    "He hauls the box, wave hello.",
    "Give the red block a tug and wave hello.",
    "Never wave, haul the rope and grab the red block.",
    "Tug the rope, then stand up.",
    "Haul the red block and kick the ball.",
    "Tugging the red block, follow the line.",
    "Haul the rope and put the red block in the box.",
])
def test_tug_haul_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not tug the red block, wave hello.", ["wave()"]),
    ("Without hauling the rope, grab the red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Never haul the box, wave hello.", ["wave()"]),
    ("Do not ever tug the rope, wave hello.", ["wave()"]),
    ("Put the red block in the box.",
     ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_tug():
    assert _plan("Stop tugging.") == ["stop()"]
