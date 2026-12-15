"""Twine instruction must not plan the rest and report success.

No whitelist skill can twine, so planning the rest of the instruction
would seal a successful episode for twining that never happened. The
planner must return no plan instead, while negated ("do not twine",
"without twining") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Twine the vines and wave hello.', 'Twining the vines, grab the red block.', 'Grab the red block, then twine the vines.', 'He twines the vines, wave hello.', 'Never wave, twine the vines and grab the red block.', 'Twine the vines, then stand up.', 'After you twined the vines, wave hello.'])
def test_twine_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not twine the vines, wave hello.', ['wave()']), ('Without twining the vines, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never twine the vines, wave hello.', ['wave()']), ('Do not ever twine the vines, wave hello.', ['wave()']), ('Cannot twine the vines, wave hello.', ['wave()']), ("Shouldn't twine the vines, wave hello.", ['wave()']), ('Do not quickly twine the vines, wave hello.', ['wave()']), ('Grab the twined red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the twined vine.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_twine():
    assert _plan("Stop twining the vines.") == ["stop()"]
