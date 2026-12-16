"""Dribble instruction must not plan the rest and report success.

No whitelist skill can dribble, so planning the rest of the instruction
would seal a successful episode for dribbling that never happened. The
planner must return no plan instead, while negated ("do not dribble",
"without dribbling") and noun/adjective uses -- including modified ones
("the red dribble bin", "the freshly dribbled red block") -- plan exactly
as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Dribble the basketball and wave hello.', 'Dribbling the basketball, grab the red block.', 'Grab the red block, then dribble the basketball.', 'He dribbles the basketball, wave hello.', 'Never wave, dribble the basketball and grab the red block.', 'Dribble the basketball, then stand up.'])
def test_dribble_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not dribble the basketball, wave hello.', ['wave()']), ('Without dribbling the basketball, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never dribble the basketball, wave hello.', ['wave()']), ('Do not ever dribble the basketball, wave hello.', ['wave()']), ('Cannot dribble the basketball, wave hello.', ['wave()']), ("Shouldn't dribble the basketball, wave hello.", ['wave()']), ('Do not quickly dribble the basketball, wave hello.', ['wave()']), ('Grab the red block near the dribble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red dribble bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly dribbled red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was dribbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly dribbled.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new dribble bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_dribble():
    assert _plan('Stop dribbling the basketball.') == ['stop()']
