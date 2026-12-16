"""Rabbet instruction must not plan the rest and report success.

No whitelist skill can rabbet, so planning the rest of the instruction
would seal a successful episode for rabbeting that never happened. The
planner must return no plan instead, while negated ("do not rabbet",
"without rabbeting", coordinated "do not grab or rabbet"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old rabbet bin", "my red rabbet bin", "the freshly rabbeted red block") --
and passive descriptions ("the red block that was rabbeted", "was just
rabbeted", "that got rabbeted", "that is getting rabbeted") plan exactly as
before, and stop still wins. "Do not only rabbet ..." stays an
instruction; "do not ever again rabbet ..." does not. The noun
exemption never covers a subject verb phrase ("The robot rabbets
the board", "The robot must rabbet the board"), while the demonstrative form
"Grab that freshly rabbeted red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Rabbet the board and wave hello.', 'Rabbeting the board, grab the red block.', 'Grab the red block, then rabbet the board.', 'He rabbets the board, wave hello.', 'Never wave, rabbet the board and grab the red block.', 'Rabbet the board, then stand up.'])
def test_rabbet_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not rabbet the board, wave hello.', ['wave()']), ('Without rabbeting the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never rabbet the board, wave hello.', ['wave()']), ('Do not ever rabbet the board, wave hello.', ['wave()']), ('Cannot rabbet the board, wave hello.', ['wave()']), ("Shouldn't rabbet the board, wave hello.", ['wave()']), ('Do not quickly rabbet the board, wave hello.', ['wave()']), ('Grab the red block near the rabbet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red rabbet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly rabbeted red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old rabbet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red rabbet bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was rabbeted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly rabbeted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got rabbeted.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets rabbeted every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting rabbeted.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or rabbet the board, stand up.', ['stand_up()']), ('Do not grab the big red block or rabbet the board, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_rabbet():
    assert _plan('Stop rabbeting the board.') == ['stop()']


def test_rabbet_review_controls():
    assert _plan('Do not only rabbet the board, wave hello.') == []
    assert _plan('Do not ever again rabbet the board, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now rabbeted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just rabbeted.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot rabbets the board, wave hello.') == []
    assert _plan('The robot must rabbet the board, wave hello.') == []
    assert _plan('Grab that freshly rabbeted red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or rabbet the wall.', []), ('Do not merely rabbet the wall, wave hello.', []), ('Do not simply rabbet the wall, wave hello.', []), ('Do not grab or rabbet the wall, wave hello.', ['wave()']), ('Do not grab the big red block or rabbet the wall, wave hello.', ['wave()']), ('The robots rabbet seams, wave hello.', []), ('The big robots rabbet seams, wave hello.', []), ('The robots quickly rabbet seams, wave hello.', []), ('Do not just rabbet the seam, wave hello.', ['wave()']), ('Do not now rabbet the seam, wave hello.', ['wave()']), ('Grab the red block near the glass rabbet bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_rabbet_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
