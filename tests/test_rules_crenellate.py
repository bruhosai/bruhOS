"""Crenellate instruction must not plan the rest and report success.

No whitelist skill can crenellate, so planning the rest of the instruction
would seal a successful episode for crenellating that never happened. The
planner must return no plan instead, while negated ("do not crenellate",
"without crenellating") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Crenellate the wall and wave hello.', 'Crenellating the wall, grab the red block.', 'Grab the red block, then crenellate the wall.', 'He crenellates the wall, wave hello.', 'Never wave, crenellate the wall and grab the red block.', 'Crenellate the wall, then stand up.', 'After you crenellated the wall, wave hello.'])
def test_crenellate_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not crenellate the wall, wave hello.', ['wave()']), ('Without crenellating the wall, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never crenellate the wall, wave hello.', ['wave()']), ('Do not ever crenellate the wall, wave hello.', ['wave()']), ('Cannot crenellate the wall, wave hello.', ['wave()']), ("Shouldn't crenellate the wall, wave hello.", ['wave()']), ('Do not quickly crenellate the wall, wave hello.', ['wave()']), ('Grab the crenellated red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the crenellated wall.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_crenellate():
    assert _plan("Stop crenellating the wall.") == ["stop()"]
