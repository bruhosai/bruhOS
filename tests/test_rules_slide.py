"""A slide instruction must not plan the rest and report success.

No whitelist skill can slide, so planning the rest of the instruction
would seal a successful episode for sliding that never happened. The
planner must return no plan instead, while negated ("do not slide",
"without sliding") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Slide the red block and wave hello.",
    "Sliding the box, grab the red block.",
    "Put the red block in the box, then slide it.",
    "He slides the box, wave hello.",
    "Never wave, slide the box and grab the red block.",
    "Slide the box, then stand up.",
])
def test_slide_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not slide the box, wave hello.", ["wave()"]),
    ("Without sliding the box, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never slide the box, wave hello.", ["wave()"]),
    ("Do not ever slide the box, wave hello.", ["wave()"]),
    ("Cannot slide the box, wave hello.", ["wave()"]),
    ("Grab the red block on the slide.", ["walk_toward(target=red_block)", "grab()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_slide():
    assert _plan("Stop sliding.") == ["stop()"]
