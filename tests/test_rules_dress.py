"""A dress instruction must not plan the rest and report success.

No whitelist skill can dress, so planning the rest of the instruction
would seal a successful episode for dressing that never happened. The
planner must return no plan instead, while negated ("do not dress",
"without dressing") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dress the doll and wave hello.', 'Dressing the doll, grab the red block.', 'Grab the red block, then dress the doll.', 'He dresses the doll, wave hello.', 'Never wave, dress the doll and grab the red block.', 'Dress the doll, then stand up.'])
def test_dress_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dress the doll, wave hello.', ['wave()']), ('Without dressing the doll, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dress the doll, wave hello.', ['wave()']), ('Do not ever dress the doll, wave hello.', ['wave()']), ('Cannot dress the doll, wave hello.', ['wave()']), ("Shouldn't dress the doll, wave hello.", ['wave()']), ('Do not quickly dress the doll, wave hello.', ['wave()']), ('Grab the red block next to a dress.', ['walk_toward(target=red_block)', 'grab()']), ('Grab my dress shirt and wave hello.', ['wave()']), ('Do not jump or dress the doll, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dress():
    assert _plan('Stop dressing the doll.') == ["stop()"]
