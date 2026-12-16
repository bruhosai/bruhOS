"""Sinter instruction must not plan the rest and report success.

No whitelist skill can sinter, so planning the rest of the instruction
would seal a successful episode for sintering that never happened. The
planner must return no plan instead, while negated ("do not sinter",
"without sintering", coordinated "do not grab or sinter"), noun/adjective
uses -- including modified and compound ones ("the red shiny new bright
big round small old sinter bin", "my red sinter bin", "the freshly sintered red block") --
and passive descriptions ("the red block that was sintered", "was just
sintered", "that got sintered", "that is getting sintered") plan exactly as
before, and stop still wins. "Do not only sinter ..." stays an
instruction; "do not ever again sinter ..." does not. The noun
exemption never covers a subject verb phrase ("The robot sinters
the powder", "The robot must sinter the powder"), while the demonstrative form
"Grab that freshly sintered red block" plans the grab.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [str(c) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


@pytest.mark.parametrize("text", ['Sinter the powder and wave hello.', 'Sintering the powder, grab the red block.', 'Grab the red block, then sinter the powder.', 'He sinters the powder, wave hello.', 'Never wave, sinter the powder and grab the red block.', 'Sinter the powder, then stand up.'])
def test_sinter_instruction_plans_nothing(text):
    assert _plan(text) == []


@pytest.mark.parametrize("text,expected", [('Wave hello.', ['wave()']), ('Grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Do not sinter the powder, wave hello.', ['wave()']), ('Without sintering the powder, grab the red block.', ['walk_toward(target=red_block)', 'grab()']), ('Never sinter the powder, wave hello.', ['wave()']), ('Do not ever sinter the powder, wave hello.', ['wave()']), ('Cannot sinter the powder, wave hello.', ['wave()']), ("Shouldn't sinter the powder, wave hello.", ['wave()']), ('Do not quickly sinter the powder, wave hello.', ['wave()']), ('Grab the red block near the sinter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red sinter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the freshly sintered red block.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near the red shiny new bright big round small old sinter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block near my red sinter bin.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was sintered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that was freshly sintered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that got sintered.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that gets sintered every spring.', ['walk_toward(target=red_block)', 'grab()']), ('Grab the red block that is getting sintered.', ['walk_toward(target=red_block)', 'grab()']), ('Do not grab or sinter the powder, stand up.', ['stand_up()']), ('Do not grab the big red block or sinter the powder, stand up.', ['stand_up()'])])
def test_plain_negated_and_noun_controls_unchanged(text, expected):
    assert _plan(text) == expected


def test_stop_still_wins_over_sinter():
    assert _plan('Stop sintering the powder.') == ['stop()']


def test_sinter_review_controls():
    assert _plan('Do not only sinter the powder, wave hello.') == []
    assert _plan('Do not ever again sinter the powder, wave hello.') == ['wave()']
    assert _plan('Grab the red block that is now sintered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('Grab the red block that was just sintered.') == ['walk_toward(target=red_block)', 'grab()']
    assert _plan('The robot sinters the powder, wave hello.') == []
    assert _plan('The robot must sinter the powder, wave hello.') == []
    assert _plan('Grab that freshly sintered red block.') == ['walk_toward(target=red_block)', 'grab()']


@pytest.mark.parametrize("text,expected", [('The robots sinter seams, wave hello.', []), ('The big robots sinter seams, wave hello.', []), ('The robots quickly sinter seams, wave hello.', []), ('Do not just sinter the seam, wave hello.', ['wave()']), ('Do not now sinter the seam, wave hello.', ['wave()']), ('Grab the red block near the glass sinter bin.', ['walk_toward(target=red_block)', 'grab()'])])
def test_sinter_plural_subject_and_just_negation_controls(text, expected):
    assert _plan(text) == expected


@pytest.mark.parametrize("text,expected", [('Do not grab the block, then wave or sinter the wall.', []), ('Do not merely sinter the wall, wave hello.', []), ('Do not simply sinter the wall, wave hello.', []), ('Do not grab or sinter the wall, wave hello.', ['wave()']), ('Do not grab the big red block or sinter the wall, wave hello.', ['wave()'])])
def test_sinter_clause_boundary_and_merely_controls(text, expected):
    assert _plan(text) == expected
