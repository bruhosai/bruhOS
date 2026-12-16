"""A slap instruction must not plan the rest and report success.

No whitelist skill slaps, so "Slap the box and wave hello."
planning [wave] would seal a successful episode for slapping that
never happened. The planner must return no plan instead, while
negated ("do not slap", "without slapping") uses plan exactly as
before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", [
    "Slap the box and wave hello.",
    "Slapping the box, grab the red block.",
    "Put the red block in the box, then slap it.",
    "He slaps the box, wave hello.",
    "Give the box a slap and wave hello.",
    "Never wave, slap the box and grab the red block.",
    "Slap the box, then stand up.",
    "Slap the red block and kick the ball.",
    "Slapping the box, follow the line.",
    "Slap the box and put the red block in the box.",
])
def test_slap_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [
    ("Wave hello.", ["wave()"]),
    ("Grab the red block.", ["walk_toward(target=red_block)", "grab()"]),
    ("Do not slap the box, wave hello.", ["wave()"]),
    ("Without slapping the box, grab the red block.",
     ["walk_toward(target=red_block)", "grab()"]),
    ("Never slap the box, wave hello.", ["wave()"]),
    ("Do not ever slap the box, wave hello.", ["wave()"]),
    ("Put the red block in the box.",
     ["detect(target=red_block)", "walk_toward(target=red_block)", "grab()",
      "walk_toward(target=box)", "release()"]),
])
def test_plain_and_negated_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_slap():
    assert _plan("Stop slapping.") == ["stop()"]
