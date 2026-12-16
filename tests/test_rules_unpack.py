"""Unpack instruction must not plan the rest and report success.

No whitelist skill can unpack, so planning the rest of the instruction
would seal a successful episode for unpacking that never happened. The
planner must return no plan instead, while negated ("do not unpack",
"without unpacking") uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Unpack the suitcase and wave hello.', 'Unpacking the suitcase, grab the red block.', 'Grab the red block, then unpack the suitcase.', 'He unpacks the suitcase, wave hello.', 'Never wave, unpack the suitcase and grab the red block.', 'Unpack the suitcase, then stand up.'])
def test_unpack_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not unpack the suitcase, wave hello.', ['wave()']), ('Without unpacking the suitcase, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never unpack the suitcase, wave hello.', ['wave()']), ('Do not ever unpack the suitcase, wave hello.', ['wave()']), ('Cannot unpack the suitcase, wave hello.', ['wave()']), ("Shouldn't unpack the suitcase, wave hello.", ['wave()']), ('Do not quickly unpack the suitcase, wave hello.', ['wave()']), ('Grab the unpacked red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_unpack():
    assert _plan('Stop unpacking the suitcase.') == ["stop()"]
