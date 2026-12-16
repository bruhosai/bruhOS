"""Dunk instruction must not plan the rest and report success.

No whitelist skill can dunk, so planning the rest of the instruction
would seal a successful episode for dunking that never happened. The
planner must return no plan instead, while negated ("do not dunk",
"without dunking") and noun/adjective uses -- including modified ones
("the red dunk bin", "the freshly dunked red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dunk the basketball and wave hello.', 'Dunking the basketball, grab the red block.', 'Grab the red block, then dunk the basketball.', 'He dunks the basketball, wave hello.', 'Never wave, dunk the basketball and grab the red block.', 'Dunk the basketball, then stand up.'])
def test_dunk_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dunk the basketball, wave hello.', ['wave()']), ('Without dunking the basketball, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dunk the basketball, wave hello.', ['wave()']), ('Do not ever dunk the basketball, wave hello.', ['wave()']), ('Cannot dunk the basketball, wave hello.', ['wave()']), ("Shouldn't dunk the basketball, wave hello.", ['wave()']), ('Do not quickly dunk the basketball, wave hello.', ['wave()']), ('Grab the red block near the dunk bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red dunk bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly dunked red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was dunked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly dunked.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new dunk bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dunk():
    assert _plan('Stop dunking the basketball.') == ['stop()']
