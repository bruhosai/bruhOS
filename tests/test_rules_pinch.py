"""A pinch instruction must not plan the rest and report success.

No whitelist skill can pinch, so planning the rest of the instruction
would seal a successful episode for pinching that never happened. The
planner must return no plan instead, while negated ("do not pinch",
"without pinching") uses plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pinch me and wave hello.', 'Pinching me, grab the red block.', 'Put the red block in the box, then pinch me.', 'He pinches me, wave hello.', 'Never wave, pinch me and grab the red block.', 'Pinch me, then stand up.'])
def test_pinch_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not pinch me, wave hello.", ["wave()"]),
    ("Without pinching me, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never pinch me, wave hello.", ["wave()"]),
    ("Do not ever pinch me, wave hello.", ["wave()"]),
    ("Cannot pinch me, wave hello.", ["wave()"]),
    ("Wave at the pinch hitter.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pinch():
    assert _plan("Stop pinching me.") == ["stop()"]
