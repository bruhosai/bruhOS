"""Embalm instruction must not plan the rest and report success.

No whitelist skill can embalm, so planning the rest of the instruction
would seal a successful episode for embalming that never happened. The
planner must return no plan instead, while negated ("do not embalm",
"without embalming", coordinated "do not grab or embalm"), noun/adjective
uses -- including modified and compound ones ("the red shiny new
embalm bin", "my red embalm bin", "the freshly embalmed red block") --
and passive descriptions ("the red block that was embalmed", "was freshly
embalmed", "that got embalmed", "that is getting embalmed") plan exactly as before, and stop still wins.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Embalm the body and wave hello.', 'Embalming the body, grab the red block.', 'Grab the red block, then embalm the body.', 'He embalms the body, wave hello.', 'Never wave, embalm the body and grab the red block.', 'Embalm the body, then stand up.'])
def test_embalm_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not embalm the body, wave hello.', ['wave()']), ('Without embalming the body, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never embalm the body, wave hello.', ['wave()']), ('Do not ever embalm the body, wave hello.', ['wave()']), ('Cannot embalm the body, wave hello.', ['wave()']), ("Shouldn't embalm the body, wave hello.", ['wave()']), ('Do not quickly embalm the body, wave hello.', ['wave()']), ('Grab the red block near the embalm bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red embalm bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly embalmed red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new embalm bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red embalm bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was embalmed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly embalmed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got embalmed.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets embalmed every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting embalmed.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or embalm the body, stand up.', ['stand_up()']), ('Do not grab the big red block or embalm the body, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_embalm():
    assert _plan('Stop embalming the body.') == ['stop()']

def test_embalm_review_controls():
    assert _plan('Do not only embalm the wall, wave hello.') == []
    assert _plan('Do not ever again embalm the wall, wave hello.') == ['wave()']
    assert _plan('Grab the red block near the red shiny new bright embalm bin.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that is now embalmed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just embalmed.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that got embalmed.') == ['walk_toward(target=red_block)', 'grab()']
