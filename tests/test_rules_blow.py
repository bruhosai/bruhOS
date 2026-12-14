"""A blow instruction must not plan the rest and report success.

No whitelist skill can blow (out a candle, bubbles, or on something), so "Blow out the candle and wave hello."
planning the rest would seal a successful episode for blowing that
never happened. The planner must return no plan instead, while
negated ("do not blow", "without blowing") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Blow out the candle and wave hello.",
    "Blowing bubbles, grab the red block.",
    "Put the red block in the box, then blow out the candle.",
    "He blows, wave hello.",
    "Blow on it and wave hello.",
    "Never wave, blow and grab the red block.",
    "Blow, then stand up.",
    "Blow and kick the ball.",
    "Blowing bubbles, follow the line.",
    "After you blew out the candle, wave hello.",
])
def test_blow_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not blow, wave hello.", ["wave()"]),
    ("Without blowing, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never blow, wave hello.", ["wave()"]),
    ("Do not ever blow, wave hello.", ["wave()"]),
    ("Wave at the blowfish.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_blow():
    assert _plan("Stop blowing.") == ["stop()"]
