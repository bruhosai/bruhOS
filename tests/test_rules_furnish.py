"""Furnish instruction must not plan the rest and report success.

No whitelist skill can furnish, so planning the rest of the instruction
would seal a successful episode for furnishing that never happened. The
planner must return no plan instead, while negated ("do not furnish",
"without furnishing", coordinated "do not grab or furnish"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
furnish bin", "my red furnish bin", "the freshly furnished red block") --
and passive descriptions ("the red block that was furnished", "was freshly
furnished") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Furnish the room and wave hello.', 'Furnishing the room, grab the red block.', 'Grab the red block, then furnish the room.', 'He furnishes the room, wave hello.', 'Never wave, furnish the room and grab the red block.', 'Furnish the room, then stand up.'])
def test_furnish_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not furnish the room, wave hello.', ['wave()']), ('Without furnishing the room, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never furnish the room, wave hello.', ['wave()']), ('Do not ever furnish the room, wave hello.', ['wave()']), ('Cannot furnish the room, wave hello.', ['wave()']), ("Shouldn't furnish the room, wave hello.", ['wave()']), ('Do not quickly furnish the room, wave hello.', ['wave()']), ('Grab the red block near the furnish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red furnish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly furnished red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new furnish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red furnish bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was furnished.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly furnished.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or furnish the room, stand up.', ['stand_up()']), ('Grab the red block that gets furnished.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab the big red block or furnish the thing, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_furnish():
    assert _plan('Stop furnishing the room.') == ['stop()']
