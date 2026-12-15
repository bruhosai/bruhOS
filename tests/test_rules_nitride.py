"""Nitride instruction must not plan the rest and report success.

No whitelist skill can nitride, so planning the rest of the instruction
would seal a successful episode for nitriding that never happened. The
planner must return no plan instead, while negated ("do not nitride",
"without nitriding", coordinated "do not grab or nitride"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old nitride bin", "my red nitride bin", "the freshly nitrided red block") --
and passive descriptions ("the red block that was nitrided", "was just
nitrided", "that got nitrided", "that is getting nitrided") plan exactly as
before, and stop still wins. "Do not only nitride ..." stays an
instruction; "do not ever again nitride ..." does not. The noun
exemption never covers a subject verb phrase ("The robot nitrides
the steel", "The robot must nitride the steel"), while the demonstrative form
"Grab that freshly nitrided red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Nitride the steel and wave hello.', 'Nitriding the steel, grab the red block.', 'Grab the red block, then nitride the steel.', 'He nitrides the steel, wave hello.', 'Never wave, nitride the steel and grab the red block.', 'Nitride the steel, then stand up.'])
def test_nitride_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not nitride the steel, wave hello.', ['wave()']), ('Without nitriding the steel, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never nitride the steel, wave hello.', ['wave()']), ('Do not ever nitride the steel, wave hello.', ['wave()']), ('Cannot nitride the steel, wave hello.', ['wave()']), ("Shouldn't nitride the steel, wave hello.", ['wave()']), ('Do not quickly nitride the steel, wave hello.', ['wave()']), ('Grab the red block near the nitride bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red nitride bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly nitrided red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old nitride bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red nitride bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was nitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly nitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got nitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets nitrided every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting nitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or nitride the steel, stand up.', ['stand_up()']), ('Do not grab the big red block or nitride the steel, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_nitride():
    assert _plan('Stop nitriding the steel.') == ['stop()']


def test_nitride_review_controls():
    assert _plan('Do not only nitride the steel, wave hello.') == []
    assert _plan('Do not ever again nitride the steel, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now nitrided.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just nitrided.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot nitrides the steel, wave hello.') == []
    assert _plan('The robot must nitride the steel, wave hello.') == []
    assert _plan('Grab that freshly nitrided red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or nitride the wall.', []), ('Do not merely nitride the wall, wave hello.', []), ('Do not simply nitride the wall, wave hello.', []), ('Do not solely nitride the wall, wave hello.', []), ('Do not grab or nitride the wall, wave hello.', ['wave()']), ('Do not grab the big red block or nitride the wall, wave hello.', ['wave()']), ('Grab the red block, neither wave nor nitride the wall.', ['walk_toward(target=red_block)', 'grab()']), ('Refrain from nitriding the wall, wave hello.', ['wave()']), ('Avoid nitriding the wall, wave hello.', ['wave()']), ('Skip nitriding the wall, wave hello.', ['wave()']), ('The robots in the lab nitride seams, wave hello.', []), ('The robots that work nitride seams, wave hello.', []), ('The police nitride trays, wave hello.', []), ('The alumni nitride trays, wave hello.', []), ('Do not grab the big red block near the blue box or nitride the wall, stand up.', ['stand_up()']), ('Grab the red block that was quickly and thoroughly nitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block which was very recently nitrided.', ['walk_toward(target=red_block)', 'grab()']), ('Nitriding is slow, wave hello.', ['wave()']), ('Nitride bins are red, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('The robots nitride seams, wave hello.', []), ('The big robots nitride seams, wave hello.', []), ('The robots quickly nitride seams, wave hello.', []), ('Do not just nitride the seam, wave hello.', ['wave()']), ('Do not now nitride the seam, wave hello.', ['wave()']), ('Grab the red block near the glass nitride bin.', ['walk_toward(target=red_block)', 'grab()']), ('The children nitride hides, wave hello.', []), ('The robots do nitride hides, wave hello.', []), ('Do not grab the block, wave or nitride the wall, stand up.', []), ('The robots often nitride seams, wave hello.', []), ('The robots together nitride seams, wave hello.', [])])
def test_nitride_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
