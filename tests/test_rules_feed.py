"""A feed instruction must not plan the rest and report success.

No whitelist skill can feed (an animal or person), so "Feed the cat and wave hello."
planning the rest would seal a successful episode for feeding that
never happened. The planner must return no plan instead, while
negated ("do not feed", "without feeding") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Feed the cat and wave hello.",
    "Feeding the dog, grab the red block.",
    "Put the red block in the box, then feed the cat.",
    "He feeds the cat, wave hello.",
    "Feed it and wave hello.",
    "Never wave, feed the cat and grab the red block.",
    "Feed the cat, then stand up.",
    "Feed the cat and kick the ball.",
    "Feeding the dog, follow the line.",
    "After you fed the cat, wave hello.",
])
def test_feed_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not feed the cat, wave hello.", ["wave()"]),
    ("Without feeding the dog, grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Never feed the cat, wave hello.", ["wave()"]),
    ("Do not ever feed the cat, wave hello.", ["wave()"]),
    ("Give feedback and wave hello.", ["wave()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_feed():
    assert _plan("Stop feeding the cat.") == ["stop()"]
