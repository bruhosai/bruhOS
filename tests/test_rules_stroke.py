"""A stroke instruction must not plan the rest and report success.

No whitelist skill strokes, so "Stroke the box and wave hello."
planning [wave] would seal a successful episode for stroking that
never happened. The planner must return no plan instead, while
negated ("do not stroke", "without stroking") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Stroke the box and wave hello.",
    "Stroking the box, grab the red block.",
    "Put the red block in the box, then stroke it.",
    "He strokes the box, wave hello.",
    "Give the box a stroke and wave hello.",
    "Never wave, stroke the box and grab the red block.",
    "Stroke the box, then stand up.",
    "Stroke the red block and kick the ball.",
    "Stroking the box, follow the line.",
    "Stroke the box and put the red block in the box.",
])
def test_stroke_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not stroke the box, wave hello.", ["wave()"]),
    ("Without stroking the box, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never stroke the box, wave hello.", ["wave()"]),
    ("Do not ever stroke the box, wave hello.", ["wave()"]),
    ("Put the red block in the box.", ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_stroke():
    assert _plan("Stop stroking.") == ["stop()"]
