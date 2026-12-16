"""Insert instruction must not plan the rest and report success.

No whitelist skill can insert, so planning the rest of the instruction
would seal a successful episode for inserting that never happened. The
planner must return no plan instead, while negated ("do not insert",
"without inserting") and noun/adjective uses -- including modified ones
("the red insert bin", "the freshly inserted red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Insert the key and wave hello.', 'Inserting the key, grab the red block.', 'Grab the red block, then insert the key.', 'He inserts the key, wave hello.', 'Never wave, insert the key and grab the red block.', 'Insert the key, then stand up.'])
def test_insert_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not insert the key, wave hello.', ['wave()']), ('Without inserting the key, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never insert the key, wave hello.', ['wave()']), ('Do not ever insert the key, wave hello.', ['wave()']), ('Cannot insert the key, wave hello.', ['wave()']), ("Shouldn't insert the key, wave hello.", ['wave()']), ('Do not quickly insert the key, wave hello.', ['wave()']), ('Grab the red block near the insert bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red insert bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly inserted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was inserted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly inserted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new insert bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_insert():
    assert _plan('Stop inserting the key.') == ['stop()']
