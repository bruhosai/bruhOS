"""Pasteurise instruction must not plan the rest and report success.

No whitelist skill can pasteurise, so planning the rest of the instruction
would seal a successful episode for pasteurising that never happened. The
planner must return no plan instead, while negated ("do not pasteurise",
"without pasteurising") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Pasteurise the milk and wave hello.', 'Pasteurising the milk, grab the red block.', 'Grab the red block, then pasteurise the milk.', 'He pasteurises the milk, wave hello.', 'Never wave, pasteurise the milk and grab the red block.', 'Pasteurise the milk, then stand up.', 'After you pasteurised the milk, wave hello.'])
def test_pasteurise_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not pasteurise the milk, wave hello.', ['wave()']), ('Without pasteurising the milk, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never pasteurise the milk, wave hello.', ['wave()']), ('Do not ever pasteurise the milk, wave hello.', ['wave()']), ('Cannot pasteurise the milk, wave hello.', ['wave()']), ("Shouldn't pasteurise the milk, wave hello.", ['wave()']), ('Do not quickly pasteurise the milk, wave hello.', ['wave()']), ('Grab the pasteurised red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the pasteurise.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_pasteurise():
    assert _plan("Stop pasteurising the milk.") == ["stop()"]
