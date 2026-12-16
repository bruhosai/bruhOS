"""A hug instruction must not plan the rest and report success.

No whitelist skill hugs, so "Hug the box and wave hello."
planning [wave] would seal a successful episode for hugging that
never happened. The planner must return no plan instead, while
negated ("do not hug", "without hugging") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Hug the box and wave hello.",
    "Hugging the box, grab the red block.",
    "Put the red block in the box, then hug it.",
    "He hugs the box, wave hello.",
    "Give the box a hug and wave hello.",
    "Never wave, hug the box and grab the red block.",
    "Hug the box, then stand up.",
    "Hug the red block and kick the ball.",
    "Hugging the box, follow the line.",
    "Hug the box and put the red block in the box.",
])
def test_hug_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not hug the box, wave hello.", ["wave()"]),
    ("Without hugging the box, grab the red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Never hug the box, wave hello.", ["wave()"]),
    ("Do not ever hug the box, wave hello.", ["wave()"]),
    ("Put the red block in the box.",
     ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_hug():
    assert _plan("Stop hugging.") == ["stop()"]
