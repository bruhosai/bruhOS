"""Homogenise instruction must not plan the rest and report success.

No whitelist skill can homogenise, so planning the rest of the instruction
would seal a successful episode for homogenising that never happened. The
planner must return no plan instead, while negated ("do not homogenise",
"without homogenising") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Homogenise the milk and wave hello.', 'Homogenising the milk, grab the red block.', 'Grab the red block, then homogenise the milk.', 'He homogenises the milk, wave hello.', 'Never wave, homogenise the milk and grab the red block.', 'Homogenise the milk, then stand up.', 'After you homogenised the milk, wave hello.'])
def test_homogenise_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not homogenise the milk, wave hello.', ['wave()']), ('Without homogenising the milk, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never homogenise the milk, wave hello.', ['wave()']), ('Do not ever homogenise the milk, wave hello.', ['wave()']), ('Cannot homogenise the milk, wave hello.', ['wave()']), ("Shouldn't homogenise the milk, wave hello.", ['wave()']), ('Do not quickly homogenise the milk, wave hello.', ['wave()']), ('Grab the homogenised red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the homogenise.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_homogenise():
    assert _plan("Stop homogenising the milk.") == ["stop()"]
