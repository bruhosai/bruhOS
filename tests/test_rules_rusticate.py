"""Rusticate instruction must not plan the rest and report success.

No whitelist skill can rusticate, so planning the rest of the instruction
would seal a successful episode for rusticating that never happened. The
planner must return no plan instead, while negated ("do not rusticate",
"without rusticating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rusticate the wall and wave hello.', 'Rusticating the wall, grab the red block.', 'Grab the red block, then rusticate the wall.', 'He rusticates the wall, wave hello.', 'Never wave, rusticate the wall and grab the red block.', 'Rusticate the wall, then stand up.', 'After you rusticated the wall, wave hello.'])
def test_rusticate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rusticate the wall, wave hello.', ['wave()']), ('Without rusticating the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rusticate the wall, wave hello.', ['wave()']), ('Do not ever rusticate the wall, wave hello.', ['wave()']), ('Cannot rusticate the wall, wave hello.', ['wave()']), ("Shouldn't rusticate the wall, wave hello.", ['wave()']), ('Do not quickly rusticate the wall, wave hello.', ['wave()']), ('Grab the rusticated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the rusticated wall.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rusticate():
    assert _plan("Stop rusticating the wall.") == ["stop()"]
