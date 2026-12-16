"""Mortise instruction must not plan the rest and report success.

No whitelist skill can mortise, so planning the rest of the instruction
would seal a successful episode for mortising that never happened. The
planner must return no plan instead, while negated ("do not mortise",
"without mortising", coordinated "do not grab or mortise"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old mortise bin", "my red mortise bin", "the freshly mortised red block") --
and passive descriptions ("the red block that was mortised", "was just
mortised", "that got mortised", "that is getting mortised") plan exactly as
before, and stop still wins. "Do not only mortise ..." stays an
instruction; "do not ever again mortise ..." does not. The noun
exemption never covers a subject verb phrase ("The robot mortises
the board", "The robot must mortise the board"), while the demonstrative form
"Grab that freshly mortised red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Mortise the board and wave hello.', 'Mortising the board, grab the red block.', 'Grab the red block, then mortise the board.', 'He mortises the board, wave hello.', 'Never wave, mortise the board and grab the red block.', 'Mortise the board, then stand up.'])
def test_mortise_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not mortise the board, wave hello.', ['wave()']), ('Without mortising the board, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never mortise the board, wave hello.', ['wave()']), ('Do not ever mortise the board, wave hello.', ['wave()']), ('Cannot mortise the board, wave hello.', ['wave()']), ("Shouldn't mortise the board, wave hello.", ['wave()']), ('Do not quickly mortise the board, wave hello.', ['wave()']), ('Grab the red block near the mortise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red mortise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly mortised red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old mortise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red mortise bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was mortised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly mortised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got mortised.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets mortised every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting mortised.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or mortise the board, stand up.', ['stand_up()']), ('Do not grab the big red block or mortise the board, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_mortise():
    assert _plan('Stop mortising the board.') == ['stop()']


def test_mortise_review_controls():
    assert _plan('Do not only mortise the board, wave hello.') == []
    assert _plan('Do not ever again mortise the board, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now mortised.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just mortised.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot mortises the board, wave hello.') == []
    assert _plan('The robot must mortise the board, wave hello.') == []
    assert _plan('Grab that freshly mortised red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or mortise the wall.', []), ('Do not merely mortise the wall, wave hello.', []), ('Do not simply mortise the wall, wave hello.', []), ('Do not grab or mortise the wall, wave hello.', ['wave()']), ('Do not grab the big red block or mortise the wall, wave hello.', ['wave()']), ('The robots mortise seams, wave hello.', []), ('The big robots mortise seams, wave hello.', []), ('The robots quickly mortise seams, wave hello.', []), ('Do not just mortise the seam, wave hello.', ['wave()']), ('Do not now mortise the seam, wave hello.', ['wave()']), ('Grab the red block near the glass mortise bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_mortise_plural_subject_clause_boundary_controls(text, expected):
    assert _plan(text) == expected
