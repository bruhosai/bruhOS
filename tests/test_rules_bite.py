"""A bite instruction must not plan the rest and report success.

No whitelist skill bites, so "Bite the apple and wave hello." planning
[wave] would seal a successful episode for biting that never happened.
The planner must return no plan instead, while negated ("do not
bite"), noun ("a bite") and "bite-sized" uses plan exactly as before,
and stop still wins. "Take a bite" is a bite request despite the
article.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Bite the apple and wave hello.",
    "Biting the apple, grab the red block.",
    "Put the red block in the box, then bite the apple.",
    "He bites the apple, wave hello.",
    "Take a bite of the apple and wave hello.",
    "Have another bite and wave hello.",
    "Never wave, bite the apple and grab the red block.",
    "Bite the apple, then stand up.",
    "Bite the apple and kick the ball.",
    "Bite the apple and follow the line.",
])
def test_bite_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not bite the apple, wave hello.", ["wave()"]),
    ("Without biting the apple, grab the red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Never bite the apple, wave hello.", ["wave()"]),
    ("Do not ever bite the apple, wave hello.", ["wave()"]),
    ("Look at the red block, there is a bite in it.",
     ["look_at(target=red_block)"]),
    ("Grab the bite-sized red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Look at the red block and count the bites.",
     ["look_at(target=red_block)"]),
    ("Put the red block in the box.",
     ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_bite():
    assert _plan("Stop biting.") == ["stop()"]
