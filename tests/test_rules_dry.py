"""A dry instruction must not plan the rest and report success.

No whitelist skill can dry, so planning the rest of the instruction
would seal a successful episode for drying that never happened. The
planner must return no plan instead, while negated ("do not dry",
"without drying") and noun/adjective uses plan exactly as before,
and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dry the block and wave hello.', 'Drying the block, grab the red block.', 'Grab the red block, then dry the block.', 'He dries the block, wave hello.', 'Never wave, dry the block and grab the red block.', 'Dry the block, then stand up.'])
def test_dry_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dry the block, wave hello.', ['wave()']), ('Without drying the block, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dry the block, wave hello.', ['wave()']), ('Do not ever dry the block, wave hello.', ['wave()']), ('Cannot dry the block, wave hello.', ['wave()']), ("Shouldn't dry the block, wave hello.", ['wave()']), ('Do not quickly dry the block, wave hello.', ['wave()']), ('Grab the dry red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab my dry erase board and wave hello.', ['wave()']), ('Do not jump or dry the dishes, grab the red block.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dry():
    assert _plan('Stop drying the block.') == ["stop()"]
